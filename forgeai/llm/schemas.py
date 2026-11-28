from typing import List, Dict, Any, Optional
from pydantic import BaseModel, Field

# --- Requirement 1 & 2: Intake & Guard ---

class ClarifyingQuestion(BaseModel):
    question_id: int
    question: str
    rationale: str
    user_response: Optional[str] = None

class GroundabilityGap(BaseModel):
    topic: str
    issue: str = Field(description="Why the provided documents cannot support this topic")
    action_taken: str = Field(description="How this is handled, e.g., added to must-refuse list or flagged")

class RequirementsDoc(BaseModel):
    title: str = "Agent Requirements Specification"
    raw_brief: str
    scope: str
    audience: str
    tone: str
    must_answer_topics: List[str]
    must_refuse_topics: List[str]
    identified_gaps: List[GroundabilityGap] = []
    clarifications_resolved: List[Dict[str, str]] = []

# --- Requirement 3: Agent Generator Declarative Specification ---

class ChunkingParams(BaseModel):
    chunk_size: int = 500
    chunk_overlap: int = 100
    strategy: str = "paragraph"  # 'paragraph', 'sentence', 'fixed'

class RetrievalParams(BaseModel):
    top_k: int = 3
    metric: str = "hybrid_bm25_cosine"
    similarity_threshold: float = 0.25

class ToolAttachment(BaseModel):
    tool_name: str
    justification: str

class OutputContract(BaseModel):
    format: str = "markdown"
    require_citations: bool = True
    citation_style: str = "Document Name, Section / Page"
    refusal_phrase: str = "I do not have sufficient information in the provided documentation to answer that."

class AgentDefinition(BaseModel):
    agent_id: str
    name: str
    version: int = 1
    description: str
    system_prompt: str
    chunking_params: ChunkingParams = Field(default_factory=ChunkingParams)
    retrieval_params: RetrievalParams = Field(default_factory=RetrievalParams)
    attached_tools: List[ToolAttachment] = []
    output_contract: OutputContract = Field(default_factory=OutputContract)

# --- Requirement 4: Eval Generator ---

class EvalCase(BaseModel):
    case_id: str
    query: str
    category: str = Field(description="answerable, out_of_scope_must_refuse, edge_case_ambiguous, edge_case_multi_doc")
    expected_grounding_docs: List[str] = []
    expected_key_facts: List[str] = []
    should_refuse: bool = False
    rationale: str = ""

class EvalSuite(BaseModel):
    domain: str
    cases: List[EvalCase] = []

# --- Requirement 5 & 6: Judge & Optimizer Loop ---

class FailureCategory(str):
    NONE = "none"
    RETRIEVAL_MISS = "retrieval_miss"
    PROMPT_DEFECT = "prompt_defect"
    HALLUCINATION = "hallucination"
    WRONG_REFUSAL = "wrong_refusal"

class CaseEvaluation(BaseModel):
    case_id: str
    query: str
    category: str
    agent_response: str
    retrieved_chunk_ids: List[str] = []
    
    # Granular scores
    is_grounded: bool
    is_correct: bool
    refused_appropriately: bool
    final_score: float = Field(ge=0.0, le=1.0)
    
    failure_category: str = "none"
    diagnostic_details: str = ""

class IterationScorecard(BaseModel):
    iteration: int
    total_cases: int
    passed_cases: int
    failed_cases: int
    pass_rate: float
    category_scores: Dict[str, float] = {}
    failure_distribution: Dict[str, int] = {}
    evaluations: List[CaseEvaluation] = []

class IterationLog(BaseModel):
    iteration: int
    target_failures: List[str]
    changes_made: Dict[str, Any]
    rationale: str
    score_before: float
    score_after: float

# --- Requirement 7: Honest Reporting ---

class HonestAuditReport(BaseModel):
    agent_name: str
    total_iterations_run: int
    initial_score: float
    final_score: float
    score_delta: float
    status: str = "PASS"  # PASS, ACCEPTABLE, BUDGET_EXHAUSTED
    per_iteration_logs: List[IterationLog] = []
    residual_failures: List[Dict[str, Any]] = []
    honest_assessment: str
    deployment_recommendation: str
