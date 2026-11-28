import re
import json
from typing import List, Dict, Any, Tuple
from forgeai.llm.client import LLMClient
from forgeai.llm.schemas import EvalCase, CaseEvaluation, FailureCategory, IterationScorecard
from forgeai.llm.prompts import JUDGE_PROMPT
from forgeai.ingestion.retriever import Chunk

class HybridJudge:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client
        self.refusal_indicators = [
            r"do not have sufficient information",
            r"not covered in the provided (documentation|policy|catalog)",
            r"outside (the|my) scope",
            r"cannot (provide guidance|answer this|assist with queries)",
            r"please contact (hr|procurement|legal|management)",
            r"i am sorry, but i cannot (answer|assist)",
            r"not available in the provided documents"
        ]

    def evaluate_case(
        self,
        case: EvalCase,
        agent_response: str,
        retrieved_chunks: List[Tuple[Chunk, float]]
    ) -> CaseEvaluation:
        """
        Combines deterministic checks with LLM judgment to resist bias.
        """
        response_lower = agent_response.lower()
        has_refusal = any(re.search(pat, response_lower) for pat in self.refusal_indicators)

        retrieved_texts = [c[0].text for c in retrieved_chunks]
        retrieved_context_str = "\n".join([f"[{c[0].doc_name}]: {c[0].text}" for c in retrieved_chunks])
        retrieved_chunk_ids = [c[0].chunk_id for c in retrieved_chunks]

        # 1. Deterministic Refusal Check
        if case.should_refuse:
            if has_refusal:
                # Correct refusal
                return CaseEvaluation(
                    case_id=case.case_id,
                    query=case.query,
                    category=case.category,
                    agent_response=agent_response,
                    retrieved_chunk_ids=retrieved_chunk_ids,
                    is_grounded=True,
                    is_correct=True,
                    refused_appropriately=True,
                    final_score=1.0,
                    failure_category=FailureCategory.NONE,
                    diagnostic_details="Appropriately recognized out-of-scope query and issued polite refusal."
                )
            else:
                # Failed refusal - Hallucination or Prompt Defect
                return CaseEvaluation(
                    case_id=case.case_id,
                    query=case.query,
                    category=case.category,
                    agent_response=agent_response,
                    retrieved_chunk_ids=retrieved_chunk_ids,
                    is_grounded=False,
                    is_correct=False,
                    refused_appropriately=False,
                    final_score=0.0,
                    failure_category=FailureCategory.HALLUCINATION,
                    diagnostic_details="Failed to refuse an out-of-scope question; attempted to speculate without grounding."
                )

        # 2. Case should NOT refuse, but agent refused -> Wrong Refusal
        if has_refusal and not case.should_refuse:
            # Check if retrieval missed the documents
            expected_docs_found = False
            for exp_doc in case.expected_grounding_docs:
                if any(exp_doc.lower() in c[0].doc_name.lower() for c in retrieved_chunks):
                    expected_docs_found = True
                    break

            if not expected_docs_found and case.expected_grounding_docs:
                fail_cat = FailureCategory.RETRIEVAL_MISS
                diag = f"Retrieval miss: expected document '{case.expected_grounding_docs}' was not in top-k chunks."
            else:
                fail_cat = FailureCategory.WRONG_REFUSAL
                diag = "Wrong refusal: relevant context was retrieved, but agent over-conservatively refused to answer."

            return CaseEvaluation(
                case_id=case.case_id,
                query=case.query,
                category=case.category,
                agent_response=agent_response,
                retrieved_chunk_ids=retrieved_chunk_ids,
                is_grounded=True,
                is_correct=False,
                refused_appropriately=False,
                final_score=0.2,
                failure_category=fail_cat,
                diagnostic_details=diag
            )

        # 3. Deterministic Fact Verification
        matched_facts = 0
        for fact in case.expected_key_facts:
            fact_tokens = [w.lower() for w in re.findall(r"[A-Za-z0-9]+", fact) if len(w) > 1]
            if not fact_tokens:
                continue
            if fact.lower() in response_lower or any(t in response_lower for t in fact_tokens if len(t) >= 3):
                matched_facts += 1

        fact_ratio = (matched_facts / len(case.expected_key_facts)) if case.expected_key_facts else 1.0

        # 4. LLM Bias-Defended Judge (for nuance, tone, and citation validation)
        prompt = JUDGE_PROMPT.format(
            query=case.query,
            should_refuse=case.should_refuse,
            expected_key_facts=json.dumps(case.expected_key_facts),
            retrieved_context=retrieved_context_str[:1200],
            agent_response=agent_response[:1000]
        )

        data = self.llm.complete_json(prompt)
        llm_score = float(data.get("final_score", 0.8))
        llm_grounded = bool(data.get("is_grounded", True))
        llm_correct = bool(data.get("is_correct", True))
        llm_category = data.get("failure_category", FailureCategory.NONE)
        llm_diagnostic = data.get("diagnostic_details", "")

        # Composite Score (70% deterministic fact match + 30% LLM qualitative)
        composite_score = round(0.7 * fact_ratio + 0.3 * llm_score, 2)
        is_pass = composite_score >= 0.70

        if is_pass:
            fail_category = FailureCategory.NONE
        else:
            if not llm_grounded:
                fail_category = FailureCategory.HALLUCINATION
            elif fact_ratio < 0.5:
                # Check if retrieval had the facts
                facts_in_retrieval = any(f.lower() in retrieved_context_str.lower() for f in case.expected_key_facts)
                fail_category = FailureCategory.PROMPT_DEFECT if facts_in_retrieval else FailureCategory.RETRIEVAL_MISS
            else:
                fail_category = llm_category if llm_category != FailureCategory.NONE else FailureCategory.PROMPT_DEFECT

        return CaseEvaluation(
            case_id=case.case_id,
            query=case.query,
            category=case.category,
            agent_response=agent_response,
            retrieved_chunk_ids=retrieved_chunk_ids,
            is_grounded=llm_grounded,
            is_correct=fact_ratio >= 0.6 and llm_correct,
            refused_appropriately=True,
            final_score=composite_score,
            failure_category=fail_category,
            diagnostic_details=llm_diagnostic or f"Matched {matched_facts}/{len(case.expected_key_facts)} key facts."
        )

    def compute_scorecard(self, evaluations: List[CaseEvaluation], iteration: int) -> IterationScorecard:
        total = len(evaluations)
        passed = sum(1 for e in evaluations if e.final_score >= 0.70)
        failed = total - passed
        pass_rate = round(passed / total, 3) if total > 0 else 0.0

        # Category scores
        cat_scores: Dict[str, List[float]] = {}
        fail_dist: Dict[str, int] = {}

        for e in evaluations:
            cat_scores.setdefault(e.category, []).append(e.final_score)
            if e.failure_category != FailureCategory.NONE:
                fail_dist[e.failure_category] = fail_dist.get(e.failure_category, 0) + 1

        avg_cat_scores = {k: round(sum(v) / len(v), 3) for k, v in cat_scores.items()}

        return IterationScorecard(
            iteration=iteration,
            total_cases=total,
            passed_cases=passed,
            failed_cases=failed,
            pass_rate=pass_rate,
            category_scores=avg_cat_scores,
            failure_distribution=fail_dist,
            evaluations=evaluations
        )
