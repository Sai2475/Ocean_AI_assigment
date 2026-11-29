# ForgeAI: The Autonomous Agent Synthesis Engine
### *Meta-Engineering Platform, Synthetic Evaluation Engine, and Self-Healing CI/CD Pipeline for Enterprise AI*

---

Deployed in Streamlit : https://forgeai-copilot.streamlit.app/

Walkthrough Video : https://drive.google.com/file/d/1l9jCUlV1lBN8HJLq7EZbaPd1YBOArxH9/view?usp=sharing
## 🌟 Executive Overview

**ForgeAI** is an enterprise meta-engineering engine that autonomously transforms a one-paragraph operational brief and raw unstructured documents into an empirical, production-grade, self-healing AI copilot.

Given only:
1. **A one-paragraph brief** (e.g. *"I need an assistant that answers HR policy questions for shore staff..."*), and
2. **A folder of documents** (PDFs, CSVs, technical documentation),

ForgeAI runs completely unattended to autonomously interview the requester, guard against impossible requests, formulate declarative agent specifications, generate a 20+ case synthetic evaluation set directly from document facts, score performance using a bias-defended judge, and execute a **critic-optimizer loop** (max 3 iterations) that diagnoses failure modes and applies surgical patches until the quality bar is met.

```mermaid
flowchart TD
    A[1-Paragraph Brief + Document Folder] --> B[1. Intake Interviewer & Dialogue]
    A --> C[2. Groundability Guard]
    B & C --> D[Structured Requirements Spec\nscope, tone, must-answer, must-refuse]
    D --> E[3. Declarative Agent Generator\nsystem prompt, chunking, retrieval, tool selection]
    E --> F[4. Synthetic Eval Generator\n>= 20 cases: answerable, out-of-scope, edge cases]
    F --> G[Generic Agent Runtime Engine]
    G --> H[5. Bias-Defended Hybrid Judge\nGrounding, correctness, refusal checks]
    H --> I{Score >= Threshold or Max Iterations?}
    I -- No (Failure Analysis) --> J[6. Critic-Optimizer Loop\nretrieval miss, prompt defect, hallucination]
    J -- Targeted Surgical Patch --> E
    I -- Yes --> K[7. Honest Quality Audit Report\nResidual edge cases & scorecards]
    K --> L[8. Runnable Product Export\nCLI & Streamlit Web UI]
```

---

## 📋 Architectural Specifications & Engine Modules

The core architecture is partitioned into 9 verified modules:

| # | Architecture Module | Implementation File | Verification & Strategy |
|---|---|---|---|
| **1** | **Scope Discovery & Intake** | `forgeai/pipeline/intake.py` | Formulates $\le 5$ clarifying questions. Supports interactive CLI dialogue or autonomous alignment, producing structured `requirements.json`. |
| **2** | **Groundability Guard** | `forgeai/pipeline/guard.py` | Cross-checks brief requests against actual document facts. Flags gaps (e.g., seafarer crew bonuses or hull welding) during intake and routes them to must-refuse lists to prevent hallucinations. |
| **3** | **Declarative Agent Compiler** | `forgeai/pipeline/generator.py` | Compiles requirements into declarative JSON: system prompt, chunking parameters, retrieval parameters, output contract, and selective tool attachments. |
| **4** | **Synthetic Eval Generator** | `forgeai/pipeline/eval_gen.py` | Synthesizes $\ge 20$ grounded test cases across 3 categories: *answerable*, *out-of-scope must-refuse*, and *edge cases (multi-document / ambiguous)*. Synthesis prompts are committed. |
| **5** | **Bias-Defended Judge** | `forgeai/pipeline/judge.py` | Hybrid architecture: deterministic refusal checks + exact entity/fact verification + LLM-as-a-judge defended against verbosity, self-preference, and position biases. |
| **6** | **Critic–Optimizer Loop** | `forgeai/pipeline/optimizer.py` | Diagnoses failures into 4 root causes (`retrieval_miss`, `prompt_defect`, `hallucination`, `wrong_refusal`). Applies targeted patches (top-k, chunk overlap, prompt constraints) without full regeneration. Max 3 iterations. |
| **7** | **Quality Audit Reporting** | `forgeai/pipeline/reporter.py` | Emits `audit_report.md` with iteration trajectory, scorecard diffs, and transparent explanations for residual edge cases without overfitting. |
| **8** | **Generic Agent Runtime** | `forgeai/runner/engine.py`<br>`forgeai/runner/cli.py` | Generic runtime engine that loads any declarative agent definition JSON and runs interactive chat with RAG and dynamic tool execution. |
| **9** | **Full Demonstrations** | `demo_runs/demo_hr_policy`<br>`demo_runs/demo_ship_spares` | Committed in full with all artifacts: requirements, definitions, generated eval sets, iteration logs, scorecards, and audit reports. |

---

## 🧰 Modular Tool Registry

ForgeAI includes a pluggable tool registry (`forgeai/tools/`):
- `csv_lookup`: Structured tabular querying (part numbers, inventory, suppliers).
- `calculator`: Deterministic arithmetic evaluation (order subtotals, volume discounts, freight surcharges).
- `get_current_weather`: Live public Open-Meteo HTTP API (lat/long conditions).
- `get_current_date`: Live timestamp and calendar lookup (deadlines, carry-forward leave dates).

> **Selective Tool Attachment Guard:**
> The factory attaches *only* what a brief and document domain strictly require. ForgeAI's tool selector ensures that an HR policy assistant is never attached to a weather or calculation tool, whereas a ship-spares assistant receives CSV lookup, calculator, and date tools.

---

## 📂 Project Repository Structure

```
Ocean_AI_assigment/
├── forgeai/                       # Core Autonomous Factory Package
│   ├── config.py                  # Environment & factory configuration
│   ├── factory.py                 # Master ForgeAIFactory orchestrator
│   ├── llm/                       # LLM Provider Adapters & Master Prompts
│   │   ├── client.py              # Multi-backend client (OpenAI, Groq, Ollama, Mock)
│   │   ├── prompts.py             # Master prompt templates for all 7 stages
│   │   └── schemas.py             # Pydantic data models & output contracts
│   ├── tools/                     # Modular Tool Registry
│   │   ├── registry.py            # ToolRegistry with schema generator & executor
│   │   ├── csv_lookup.py          # Tabular CSV query tool
│   │   ├── calculator.py          # Deterministic arithmetic calculator
│   │   ├── weather.py             # Open-Meteo public API tool
│   │   └── datetime_tool.py       # Real-time date & timestamp tool
│   ├── ingestion/                 # Document Parsing & Retrieval
│   │   ├── reader.py              # Multi-format reader (PDF, CSV, TXT, MD)
│   │   ├── chunker.py             # Strategy-based chunker (paragraph, sentence, fixed)
│   │   └── retriever.py           # Hybrid BM25 lexical + Cosine semantic retriever
│   ├── pipeline/                  # The 7 Factory Stages
│   │   ├── intake.py              # Stage 1: Intake Interviewer
│   │   ├── guard.py               # Stage 2: Groundability Guard
│   │   ├── generator.py           # Stage 3: Declarative Agent Generator
│   │   ├── eval_gen.py            # Stage 4: Synthetic Eval Suite Generator
│   │   ├── judge.py               # Stage 5: Bias-Defended Hybrid Judge
│   │   ├── optimizer.py           # Stage 6: Critic-Optimizer Loop
│   │   └── reporter.py            # Stage 7: Honest Audit Reporter
│   └── runner/                    # Generic Chat Engine
│       ├── engine.py              # Runtime executing any agent definition
│       └── cli.py                 # Terminal REPL interactive chat
├── demo_datasets/                 # Committed Datasets for Both Demonstrations
│   ├── hr_policy/                 # Demo 1: HR Policy Assistant
│   │   ├── brief.txt              # One-paragraph brief
│   │   ├── synthesis_prompt.md    # Committed generation constraints
│   │   └── documents/             # 3 Policy PDFs (Leave, Remote Work, Code of Conduct)
│   └── ship_spares/               # Demo 2: Ship-Spares Procurement Copilot
│       ├── brief.txt              # One-paragraph brief
│       ├── synthesis_prompt.md    # Committed generation constraints
│       └── documents/             # Catalogue CSV + Terms PDF + Emergency SOP PDF
├── demo_runs/                     # Committed End-to-End Run Artifacts
│   ├── demo_hr_policy/            # Demo 1 Complete Output Artifacts
│   │   ├── requirements.json      # Structured requirements document
│   │   ├── agent_definition.json  # Declarative agent specification
│   │   ├── eval_set.json          # 20+ synthetic evaluation test cases
│   │   ├── scorecard.json         # Iteration scorecards & case evaluations
│   │   ├── iteration_logs.json    # Optimizer diffs, rationale, and score trajectory
│   │   └── audit_report.md        # Comprehensive quality audit report
│   └── demo_ship_spares/          # Demo 2 Complete Output Artifacts
│       ├── requirements.json
│       ├── agent_definition.json
│       ├── eval_set.json
│       ├── scorecard.json
│       ├── iteration_logs.json
│       └── audit_report.md
├── scripts/                       # CLI Execution Scripts
│   ├── generate_demo_docs.py      # Synthesizes realistic PDF & CSV datasets
│   ├── run_factory.py             # CLI entrypoint to build any agent from brief + docs
│   └── run_chat.py                # CLI entrypoint to chat with any generated agent
├── app.py                         # Streamlit Interactive Web Application
├── requirements.txt               # Python package dependencies
└── README.md                      # Comprehensive documentation
```

---

## 🚀 Quickstart Guide

### 1. Installation
Clone the repository and install dependencies:
```bash
git clone https://github.com/Sai2475/Ocean_AI_assigment.git
cd Ocean_AI_assigment
pip install -r requirements.txt
```

### 2. Run ForgeAI on Any Unseen Brief & Document Folder
To build and evaluate an agent unattended:
```bash
# Set PYTHONPATH
$env:PYTHONPATH="."   # (Windows PowerShell) or export PYTHONPATH="." (Linux/macOS)

# Run Factory on Shore HR Policy
python scripts/run_factory.py \
  --brief-file demo_datasets/hr_policy/brief.txt \
  --doc-folder demo_datasets/hr_policy/documents \
  --output-dir demo_runs/demo_hr_policy \
  --agent-id shore_hr_assistant_v1 \
  --agent-name "ShoreStaff HR Policy Assistant"

# Run Factory on Ship-Spares Procurement
python scripts/run_factory.py \
  --brief-file demo_datasets/ship_spares/brief.txt \
  --doc-folder demo_datasets/ship_spares/documents \
  --output-dir demo_runs/demo_ship_spares \
  --agent-id ship_spares_copilot_v1 \
  --agent-name "ShipSpares Procurement Copilot"
```

### 3. Interactive Chat with Any Produced Agent
```bash
python scripts/run_chat.py \
  --agent-path demo_runs/demo_hr_policy/agent_definition.json \
  --doc-folder demo_datasets/hr_policy/documents
```

### 4. Launch the Streamlit Web Application
```bash
streamlit run app.py
```
The web dashboard provides:
1. **Platform Overview**: High-level platform architecture, telemetry, and pre-built corpora.
2. **Agent Factory**: Run the factory visually with real-time logs and progress meters.
3. **Evaluation & Audit**: Inspect case-by-case pass/fail evaluations and mermaid iteration charts.
4. **Copilot Playground**: Chat with the generated agent and see live document citations and tool executions (`csv_lookup`, `calculator`, etc.).
5. **Regression Testing**: Review test suites and analyze category coverage.

---

## 🔬 Failure Modes & The Critic-Optimizer Loop

ForgeAI classifies every eval failure into one of 4 strict categories:
1. `retrieval_miss`: The necessary source chunk was not retrieved in top-$k$.
   - **Targeted Fix**: Increases retrieval $k$, adjusts chunk overlap, or lowers similarity threshold.
2. `prompt_defect`: The fact was retrieved, but the agent failed to articulate it or over-conservatively refused.
   - **Targeted Fix**: Injects anti-over-refusal instructions and task-specific guidelines.
3. `hallucination`: The agent attempted to answer an ungrounded or out-of-scope question without evidence.
   - **Targeted Fix**: Injects strict negative guardrails and reinforces refusal triggers.
4. `wrong_refusal`: The agent refused an answerable question supported by documents.
   - **Targeted Fix**: Re-calibrates refusal boundaries and cross-document synthesis rules.

Every iteration diff, rationale, target failures, and before/after score are logged in `iteration_logs.json`.

---

## 🏆 Key Enterprise Capabilities

- **Modern Glassmorphic Web UI (`app.py`)**: Real-time visual factory monitor, live chat, and audit reports.
- **Human Checkpoint Mode**: Requester can inspect and modify requirements before compilation.
- **Budget Enforcement & Early Stopping**: Halts loop when target threshold or marginal gains plateau.
- **Multi-Provider LLM Abstraction**: Seamlessly supports OpenAI, Groq, Ollama, and offline deterministic simulation mode.
- **Bias-Defended Hybrid Judge**: Combines deterministic fact/entity verification with bias-defended LLM evaluations.
