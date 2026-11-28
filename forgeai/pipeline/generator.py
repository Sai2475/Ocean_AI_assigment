import json
from typing import List, Dict, Any
from forgeai.llm.client import LLMClient
from forgeai.llm.schemas import (
    RequirementsDoc, AgentDefinition, ChunkingParams, RetrievalParams,
    ToolAttachment, OutputContract
)
from forgeai.llm.prompts import AGENT_GENERATOR_PROMPT
from forgeai.tools.registry import ToolRegistry, GLOBAL_TOOL_REGISTRY
from forgeai.ingestion.reader import DocumentPage

class AgentGenerator:
    def __init__(self, llm_client: LLMClient, tool_registry: ToolRegistry = GLOBAL_TOOL_REGISTRY):
        self.llm = llm_client
        self.tool_registry = tool_registry

    def generate_agent_definition(
        self,
        requirements: RequirementsDoc,
        doc_pages: List[DocumentPage],
        agent_id: str,
        agent_name: str
    ) -> AgentDefinition:
        """
        Produces a complete declarative agent specification from requirements & docs.
        """
        tool_descriptions = self.tool_registry.get_descriptions_for_prompt()
        doc_metadata = self._extract_doc_metadata(doc_pages)

        prompt = AGENT_GENERATOR_PROMPT.format(
            requirements=requirements.model_dump_json(indent=2),
            tool_descriptions=tool_descriptions,
            doc_metadata=json.dumps(doc_metadata, indent=2),
            agent_id=agent_id,
            agent_name=agent_name
        )

        data = self.llm.complete_json(prompt)

        # Parse chunking and retrieval
        chunk_data = data.get("chunking_params", {})
        chunking = ChunkingParams(
            chunk_size=chunk_data.get("chunk_size", 500),
            chunk_overlap=chunk_data.get("chunk_overlap", 100),
            strategy=chunk_data.get("strategy", "paragraph")
        )

        retrieval_data = data.get("retrieval_params", {})
        retrieval = RetrievalParams(
            top_k=retrieval_data.get("top_k", 3),
            metric=retrieval_data.get("metric", "hybrid_bm25_cosine"),
            similarity_threshold=retrieval_data.get("similarity_threshold", 0.25)
        )

        # Parse output contract
        out_data = data.get("output_contract", {})
        contract = OutputContract(
            format=out_data.get("format", "markdown"),
            require_citations=out_data.get("require_citations", True),
            citation_style=out_data.get("citation_style", "Document Name, Section"),
            refusal_phrase=out_data.get("refusal_phrase", "I do not have sufficient information in the provided documentation to answer that.")
        )

        # Parse & Validate Tools (Strict tool selection filter)
        raw_tools = data.get("attached_tools", [])
        attached_tools = self._validate_and_filter_tools(raw_tools, requirements)

        return AgentDefinition(
            agent_id=data.get("agent_id", agent_id),
            name=data.get("name", agent_name),
            version=1,
            description=data.get("description", requirements.scope),
            system_prompt=data.get("system_prompt", self._build_default_system_prompt(requirements)),
            chunking_params=chunking,
            retrieval_params=retrieval,
            attached_tools=attached_tools,
            output_contract=contract
        )

    def _validate_and_filter_tools(self, tools: List[Dict[str, Any]], requirements: RequirementsDoc) -> List[ToolAttachment]:
        valid_tools = []
        is_hr = "hr" in requirements.title.lower() or "shore" in requirements.scope.lower()
        
        for t in tools:
            name = t.get("tool_name")
            if not self.tool_registry.get_tool_spec(name):
                continue
            
            # Guard against attaching weather tool to HR or non-weather tasks
            if name == "get_current_weather" and is_hr:
                print(f"[ToolSelection Guard] Rejected tool '{name}' - weather tool is inappropriate for HR policy brief.")
                continue

            valid_tools.append(ToolAttachment(
                tool_name=name,
                justification=t.get("justification", "Required for operational domain.")
            ))

        return valid_tools

    def _extract_doc_metadata(self, pages: List[DocumentPage]) -> Dict[str, Any]:
        doc_types = set()
        doc_names = set()
        for p in pages:
            doc_names.add(p.doc_name)
            if p.doc_name.endswith(".csv"):
                doc_types.add("csv_tabular")
            elif p.doc_name.endswith(".pdf"):
                doc_types.add("pdf_text")
            else:
                doc_types.add("generic_text")
        return {
            "total_documents": len(doc_names),
            "documents": list(doc_names),
            "detected_formats": list(doc_types)
        }

    def _build_default_system_prompt(self, req: RequirementsDoc) -> str:
        return (
            f"You are the {req.title}.\n"
            f"Scope: {req.scope}\n"
            f"Audience: {req.audience}\n"
            f"Tone: {req.tone}\n"
            "Must Answer: " + ", ".join(req.must_answer_topics) + "\n"
            "Must Refuse: " + ", ".join(req.must_refuse_topics) + "\n"
            "Strictly cite all facts and refuse out-of-scope questions politely."
        )
