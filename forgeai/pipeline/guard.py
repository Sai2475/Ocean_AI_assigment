from typing import List, Dict, Any
from forgeai.llm.client import LLMClient
from forgeai.llm.schemas import GroundabilityGap
from forgeai.llm.prompts import GROUNDABILITY_GUARD_PROMPT
from forgeai.ingestion.reader import DocumentPage

class GroundabilityGuard:
    def __init__(self, llm_client: LLMClient):
        self.llm = llm_client

    def inspect_and_guard(self, brief: str, doc_pages: List[DocumentPage]) -> List[GroundabilityGap]:
        """
        Cross-checks brief against document contents and returns flagged gaps.
        """
        doc_summary = self._summarize_docs(doc_pages)
        prompt = GROUNDABILITY_GUARD_PROMPT.format(
            brief=brief,
            doc_summary=doc_summary
        )

        data = self.llm.complete_json(prompt)
        raw_gaps = data.get("gaps", [])

        gaps: List[GroundabilityGap] = []
        for g in raw_gaps:
            gaps.append(GroundabilityGap(
                topic=g.get("topic", "Unspecified topic"),
                issue=g.get("issue", "Requested in brief but missing from document corpus."),
                action_taken=g.get("action_taken", "Explicitly routed to must-refuse list.")
            ))

        return gaps

    def _summarize_docs(self, doc_pages: List[DocumentPage]) -> str:
        docs_map: Dict[str, str] = {}
        for p in doc_pages:
            if p.doc_name not in docs_map:
                docs_map[p.doc_name] = p.content[:350].replace("\n", " ")
        return "\n".join([f"- {name}: {snippet}..." for name, snippet in docs_map.items()])
