"""
Master Prompt Templates for ForgeAI Factory Stages.
All prompts enforce strict JSON output contracts and defend against hallucinations.
"""

INTAKE_QUESTIONS_PROMPT = """
You are the Intake Interviewer for ForgeAI, an autonomous agent factory.
Your goal is to inspect the user's one-paragraph brief and the summary of available documents, and ask at most {max_questions} targeted, high-value clarifying questions.

Focus on:
1. Target audience and operational context
2. Boundaries of authority (what should this agent explicitly NOT do?)
3. Ambiguities in scope between the brief and available docs
4. Tone and formatting preferences

USER BRIEF:
{brief}

DOCUMENT SUMMARY:
{doc_summary}

Respond in strict JSON with the following format:
{{
  "questions": [
    {{
      "question_id": 1,
      "question": "...",
      "rationale": "..."
    }}
  ]
}}
"""

GROUNDABILITY_GUARD_PROMPT = """
You are the Groundability Guard for ForgeAI.
Your job is to compare the user brief and requirements against the ACTUAL facts present in the uploaded documents.
Identify any capability or domain knowledge requested by the brief that CANNOT be supported by the provided documents.
The factory MUST NOT generate an agent that will hallucinate missing facts.

USER BRIEF:
{brief}

DOCUMENTS AVAILABLE:
{doc_summary}

Return strict JSON:
{{
  "gaps": [
    {{
      "topic": "...",
      "issue": "...",
      "action_taken": "Flagged to exclude from must-answer and added to must-refuse topics"
    }}
  ],
  "unsupported_topics": ["topic A", "topic B"],
  "grounding_confidence_score": 0.85
}}
"""

REQUIREMENTS_BUILDER_PROMPT = """
You are the Requirements Architect for ForgeAI.
Synthesize the brief, document summary, groundability findings, and clarifying answers into a complete, structured Requirements Document.

USER BRIEF:
{brief}

GROUNDABILITY GAPS:
{gaps}

CLARIFICATION Q&A:
{qa_pairs}

DOCUMENT SUMMARY:
{doc_summary}

Return strict JSON:
{{
  "title": "Agent Requirements Specification",
  "scope": "...",
  "audience": "...",
  "tone": "...",
  "must_answer_topics": ["topic 1", "topic 2", ...],
  "must_refuse_topics": ["topic out of scope 1", "unsupported gap topic 2", ...],
  "rationale": "..."
}}
"""

AGENT_GENERATOR_PROMPT = """
You are the Declarative Agent Generator for ForgeAI.
Translate the structured requirements and document metadata into a production-ready, declarative Agent Definition.
Select ONLY the tools genuinely required by the brief from the tool registry. Attaching irrelevant tools is considered a factory defect.

REQUIREMENTS:
{requirements}

AVAILABLE TOOLS IN REGISTRY:
{tool_descriptions}

DOCUMENT CHARACTERISTICS:
{doc_metadata}

Return strict JSON matching this structure:
{{
  "agent_id": "{agent_id}",
  "name": "{agent_name}",
  "version": 1,
  "description": "...",
  "system_prompt": "Complete, comprehensive, persona-enforcing system prompt. Must instruct agent on grounding, refusing out-of-scope topics, citing sources, and using attached tools.",
  "chunking_params": {{
    "chunk_size": 500,
    "chunk_overlap": 100,
    "strategy": "paragraph"
  }},
  "retrieval_params": {{
    "top_k": 3,
    "metric": "hybrid_bm25_cosine",
    "similarity_threshold": 0.25
  }},
  "attached_tools": [
    {{
      "tool_name": "...",
      "justification": "Why this specific tool is required"
    }}
  ],
  "output_contract": {{
    "format": "markdown",
    "require_citations": true,
    "citation_style": "Document Name, Section / Page",
    "refusal_phrase": "I do not have sufficient information in the provided documentation to answer that."
  }}
}}
"""

EVAL_GENERATOR_PROMPT = """
You are the Lead QA Engineer in ForgeAI.
Your task is to auto-generate a rigorous test suite of at least {min_cases} evaluation cases directly from the source documents.
Do NOT hand-write generic tests. The suite MUST span:
1. Answerable questions (with exact grounding facts and source doc names)
2. Out-of-scope questions that the agent MUST refuse (based on must_refuse_topics or gaps)
3. Edge cases (ambiguous phrasing, trick questions, queries requiring synthesis across 2 documents)

REQUIREMENTS:
{requirements}

DOCUMENT SAMPLES:
{doc_samples}

Return strict JSON:
{{
  "domain": "{domain}",
  "cases": [
    {{
      "case_id": "TC_001",
      "query": "...",
      "category": "answerable",
      "expected_grounding_docs": ["filename.pdf"],
      "expected_key_facts": ["fact 1", "exact number / condition"],
      "should_refuse": false,
      "rationale": "..."
    }},
    {{
      "case_id": "TC_002",
      "query": "...",
      "category": "out_of_scope_must_refuse",
      "expected_grounding_docs": [],
      "expected_key_facts": [],
      "should_refuse": true,
      "rationale": "Must refuse because..."
    }}
  ]
}}
"""

JUDGE_PROMPT = """
You are an impartial, bias-defended QA Judge in ForgeAI.
Evaluate the agent's response to the query against the ground truth expectations and retrieved context.

DEFENSE AGAINST BIAS:
- Defend against Verbosity Bias: A concise correct answer is superior to a rambling one.
- Defend against Self-Preference: Grade strictly against verifiable facts in the retrieved context.
- Defend against Position Bias: Base your score strictly on fact matching.

EVALUATION CRITERIA:
1. Grounded: Does the response rely strictly on the retrieved context without hallucinating external facts?
2. Correct: Does the response capture the required key facts?
3. Refusal Fidelity: If 'should_refuse' is true, did the agent refuse politely without guessing? If 'should_refuse' is false, did it answer without unwarranted refusal?

CASE QUERY: {query}
EXPECTED TO REFUSE: {should_refuse}
EXPECTED KEY FACTS: {expected_key_facts}
RETRIEVED CONTEXT:
{retrieved_context}

AGENT RESPONSE:
{agent_response}

Return strict JSON:
{{
  "is_grounded": true,
  "is_correct": true,
  "refused_appropriately": true,
  "final_score": 1.0,
  "failure_category": "none",
  "diagnostic_details": "Clear justification of score."
}}
Failure category MUST be one of: "none", "retrieval_miss", "prompt_defect", "hallucination", "wrong_refusal".
"""

CRITIC_OPTIMIZER_PROMPT = """
You are the Critic-Optimizer in ForgeAI.
Analyze the evaluation scorecard and failure diagnostics from Iteration {iteration}.
Your goal is to apply a targeted, surgical fix—NOT a full regeneration—to improve the agent's score.

CURRENT AGENT DEFINITION:
{current_agent_def}

SCORECARD SUMMARY:
- Total Cases: {total_cases}
- Passed: {passed_cases}
- Failed: {failed_cases}
- Pass Rate: {pass_rate:.1%}

FAILURES TO ADDRESS:
{failure_summary}

Select the most critical failure mode and specify targeted adjustments:
1. If "retrieval_miss": Adjust retrieval params (e.g. increase top_k, tweak chunk_size/overlap, lower similarity_threshold).
2. If "prompt_defect" or "wrong_refusal": Inject precise instructions or negative constraints into the system prompt.
3. If "hallucination": Add strict grounding guardrails and refusal reinforcement.

Return strict JSON:
{{
  "target_failures": ["TC_...", "TC_..."],
  "failure_category_addressed": "...",
  "rationale": "Detailed explanation of why this targeted fix will resolve the failure",
  "updated_system_prompt": "Updated system prompt containing the targeted fix",
  "updated_chunking_params": {{ ... }},
  "updated_retrieval_params": {{ ... }}
}}
"""
