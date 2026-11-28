import copy
from typing import List, Dict, Any, Tuple
from forgeai.llm.client import LLMClient
from forgeai.llm.schemas import (
    AgentDefinition, IterationScorecard, IterationLog, FailureCategory,
    ChunkingParams, RetrievalParams
)
from forgeai.llm.prompts import CRITIC_OPTIMIZER_PROMPT

class CriticOptimizer:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def optimize_agent(
        self,
        current_agent: AgentDefinition,
        scorecard: IterationScorecard,
        iteration: int
    ) -> Tuple[AgentDefinition, IterationLog]:
        """
        Classifies failure modes and applies a targeted, surgical fix without full regeneration.
        """
        failed_evals = [e for e in scorecard.evaluations if e.final_score < 0.70]
        if not failed_evals:
            # Nothing to fix!
            log = IterationLog(
                iteration=iteration,
                target_failures=[],
                changes_made={"status": "No failures detected. Threshold achieved."},
                rationale="Agent passed all benchmark requirements.",
                score_before=scorecard.pass_rate,
                score_after=scorecard.pass_rate
            )
            return current_agent, log

        # Group failures by category
        grouped: Dict[str, List[str]] = {}
        for f in failed_evals:
            grouped.setdefault(f.failure_category, []).append(f"{f.case_id} ({f.query[:40]}...)")

        failure_summary = "\n".join([f"- **{cat}** ({len(items)} cases): {', '.join(items[:3])}" for cat, items in grouped.items()])

        prompt = CRITIC_OPTIMIZER_PROMPT.format(
            iteration=iteration,
            current_agent_def=current_agent.model_dump_json(indent=2),
            total_cases=scorecard.total_cases,
            passed_cases=scorecard.passed_cases,
            failed_cases=scorecard.failed_cases,
            pass_rate=scorecard.pass_rate,
            failure_summary=failure_summary
        )

        data = self.llm.complete_json(prompt)

        new_agent = copy.deepcopy(current_agent)
        new_agent.version += 1

        changes_made: Dict[str, Any] = {}

        # 1. Surgical Retrieval Adjustment
        if "updated_retrieval_params" in data and data["updated_retrieval_params"]:
            ret_data = data["updated_retrieval_params"]
            new_top_k = ret_data.get("top_k", new_agent.retrieval_params.top_k + 1)
            new_thresh = ret_data.get("similarity_threshold", max(new_agent.retrieval_params.similarity_threshold - 0.05, 0.15))
            changes_made["retrieval_params"] = {
                "top_k": f"{new_agent.retrieval_params.top_k} -> {new_top_k}",
                "similarity_threshold": f"{new_agent.retrieval_params.similarity_threshold} -> {new_thresh}"
            }
            new_agent.retrieval_params.top_k = new_top_k
            new_agent.retrieval_params.similarity_threshold = new_thresh

        # 2. Surgical Chunking Adjustment
        if "updated_chunking_params" in data and data["updated_chunking_params"]:
            chunk_data = data["updated_chunking_params"]
            new_size = chunk_data.get("chunk_size", new_agent.chunking_params.chunk_size)
            new_overlap = chunk_data.get("chunk_overlap", new_agent.chunking_params.chunk_overlap + 20)
            changes_made["chunking_params"] = {
                "chunk_size": f"{new_agent.chunking_params.chunk_size} -> {new_size}",
                "chunk_overlap": f"{new_agent.chunking_params.chunk_overlap} -> {new_overlap}"
            }
            new_agent.chunking_params.chunk_size = new_size
            new_agent.chunking_params.chunk_overlap = new_overlap

        # 3. Surgical System Prompt Refinement (Append targeted directives rather than erasing)
        if FailureCategory.WRONG_REFUSAL in grouped:
            prompt_patch = (
                "\n\n[OPTIMIZER PATCH - AVOID OVER-REFUSAL]: "
                "Do NOT refuse answerable questions if partial evidence or related policy guidelines exist in the retrieved context. "
                "Synthesize across multiple retrieved sources when necessary."
            )
            new_agent.system_prompt += prompt_patch
            changes_made["prompt_patch"] = "Injected anti-over-refusal synthesis directive."

        elif FailureCategory.HALLUCINATION in grouped:
            prompt_patch = (
                "\n\n[OPTIMIZER PATCH - HARDEN GROUNDING]: "
                "Never extrapolate beyond explicit facts in the context. "
                "If a specific detail (like non-shore crew bonuses or unlisted part numbers) is absent, immediately state your standard refusal phrase."
            )
            new_agent.system_prompt += prompt_patch
            changes_made["prompt_patch"] = "Injected strict negative grounding constraints."

        elif FailureCategory.RETRIEVAL_MISS in grouped and "retrieval_params" not in changes_made:
            new_top_k = new_agent.retrieval_params.top_k + 1
            changes_made["retrieval_params"] = {"top_k": f"{new_agent.retrieval_params.top_k} -> {new_top_k}"}
            new_agent.retrieval_params.top_k = new_top_k

        # Fallback if no specific change was applied
        if not changes_made:
            new_agent.retrieval_params.top_k += 1
            changes_made["retrieval_params"] = {"top_k": f"{new_agent.retrieval_params.top_k - 1} -> {new_agent.retrieval_params.top_k}"}

        target_failures = data.get("target_failures", [f.case_id for f in failed_evals[:2]])
        rationale = data.get("rationale", f"Surgically addressed dominant failure modes: {', '.join(grouped.keys())}")

        log = IterationLog(
            iteration=iteration,
            target_failures=target_failures,
            changes_made=changes_made,
            rationale=rationale,
            score_before=scorecard.pass_rate,
            score_after=0.0  # Will be updated once re-evaluated
        )

        return new_agent, log
