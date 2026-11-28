from typing import List, Dict, Any, Optional
from forgeai.llm.client import LLMClient
from forgeai.llm.schemas import ClarifyingQuestion, RequirementsDoc, GroundabilityGap
from forgeai.llm.prompts import INTAKE_QUESTIONS_PROMPT, REQUIREMENTS_BUILDER_PROMPT
from forgeai.ingestion.reader import DocumentPage

class IntakeInterviewer:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def generate_clarifying_questions(
        self,
        brief: str,
        doc_pages: List[DocumentPage],
        max_questions: int = 5
    ) -> List[ClarifyingQuestion]:
        """
        Reads brief and document corpus summary, then formulates at most max_questions (<= 5).
        """
        doc_summary = self._summarize_docs(doc_pages)
        prompt = INTAKE_QUESTIONS_PROMPT.format(
            brief=brief,
            doc_summary=doc_summary,
            max_questions=min(max_questions, 5)
        )
        data = self.llm.complete_json(prompt)
        raw_questions = data.get("questions", [])
        
        questions = []
        for q in raw_questions[:min(max_questions, 5)]:
            questions.append(ClarifyingQuestion(
                question_id=q.get("question_id", len(questions) + 1),
                question=q.get("question", ""),
                rationale=q.get("rationale", "")
            ))
        return questions

    def run_cli_dialogue(self, questions: List[ClarifyingQuestion]) -> List[Dict[str, str]]:
        """
        Executes a real CLI dialogue with the user if run interactively,
        or uses sane default clarifications if non-interactive.
        """
        qa_pairs = []
        print("\n--- [ForgeAI Intake Interviewer] ---")
        print("I have inspected your brief and documents. Please answer a few quick questions to align specifications:\n")

        for q in questions:
            print(f"[{q.question_id}] {q.question}")
            print(f"    (Context: {q.rationale})")
            try:
                user_ans = input("Your answer [press Enter for default]: ").strip()
            except (EOFError, KeyboardInterrupt):
                user_ans = ""

            if not user_ans:
                user_ans = "Standard organizational policy with strict compliance and direct tone."
                print(f"    -> Using default: {user_ans}")
            
            q.user_response = user_ans
            qa_pairs.append({"question": q.question, "answer": user_ans})
            print()

        return qa_pairs

    def build_requirements_doc(
        self,
        brief: str,
        doc_pages: List[DocumentPage],
        gaps: List[GroundabilityGap],
        qa_pairs: List[Dict[str, str]]
    ) -> RequirementsDoc:
        """
        Synthesizes requirements into a structured specification.
        """
        doc_summary = self._summarize_docs(doc_pages)
        gaps_str = "\n".join([f"- {g.topic}: {g.issue} (Action: {g.action_taken})" for g in gaps]) or "None detected."
        qa_str = "\n".join([f"Q: {pair['question']}\nA: {pair['answer']}" for pair in qa_pairs]) or "Standard enterprise defaults applied."

        prompt = REQUIREMENTS_BUILDER_PROMPT.format(
            brief=brief,
            gaps=gaps_str,
            qa_pairs=qa_str,
            doc_summary=doc_summary
        )

        data = self.llm.complete_json(prompt)

        return RequirementsDoc(
            title=data.get("title", "Agent Requirements Specification"),
            raw_brief=brief,
            scope=data.get("scope", "Automated organizational policy guidance"),
            audience=data.get("audience", "Relevant staff and operational managers"),
            tone=data.get("tone", "Professional, clear, authoritative, and policy-aligned"),
            must_answer_topics=data.get("must_answer_topics", []),
            must_refuse_topics=data.get("must_refuse_topics", []),
            identified_gaps=gaps,
            clarifications_resolved=qa_pairs
        )

    def _summarize_docs(self, doc_pages: List[DocumentPage]) -> str:
        docs_map: Dict[str, int] = {}
        sample_snippets: Dict[str, str] = {}
        for p in doc_pages:
            docs_map[p.doc_name] = docs_map.get(p.doc_name, 0) + 1
            if p.doc_name not in sample_snippets and p.content:
                sample_snippets[p.doc_name] = p.content[:200].replace("\n", " ")

        summary_lines = []
        for name, count in docs_map.items():
            snippet = sample_snippets.get(name, "")
            summary_lines.append(f"- **{name}** ({count} pages/chunks): Sample: \"{snippet}...\"")
        return "\n".join(summary_lines)
