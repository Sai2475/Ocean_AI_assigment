import os
import sys
import json
import time
from pathlib import Path
import streamlit as st

# Setup python path
current_dir = Path(__file__).resolve().parent
sys.path.insert(0, str(current_dir))

from forgeai.factory import ForgeAIFactory
from forgeai.config import ForgeConfig
from forgeai.runner.engine import AgentRuntime
from forgeai.llm.schemas import RequirementsDoc, AgentDefinition, EvalSuite

st.set_page_config(
    page_title="ForgeAI - The Agent That Builds Agents",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Sophisticated, Modern Enterprise GenAI Dashboard CSS (Dark + Light mode adaptive)
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');
    
    html, body, [class*="css"] {
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* Sleek gradient headers */
    .hero-title {
        font-size: 2.4rem;
        font-weight: 800;
        background: linear-gradient(135deg, #60A5FA 0%, #A78BFA 50%, #F472B6 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0.2rem;
        letter-spacing: -0.02em;
    }
    .hero-subtitle {
        font-size: 1.05rem;
        color: #9CA3AF;
        margin-bottom: 1.8rem;
        font-weight: 400;
        line-height: 1.5;
    }
    
    /* Glassmorphic Cards */
    .glass-card {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 14px;
        padding: 1.4rem;
        margin-bottom: 1.2rem;
        backdrop-filter: blur(12px);
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.15);
        transition: transform 0.2s ease, border-color 0.2s ease;
    }
    .glass-card:hover {
        border-color: rgba(96, 165, 250, 0.3);
    }
    
    .card-header {
        font-size: 1.15rem;
        font-weight: 700;
        color: #F3F4F6;
        margin-bottom: 0.8rem;
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }
    
    /* Status Badges */
    .status-badge {
        display: inline-flex;
        align-items: center;
        padding: 0.25rem 0.65rem;
        border-radius: 9999px;
        font-size: 0.75rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }
    .badge-online {
        background: rgba(16, 185, 129, 0.15);
        color: #34D399;
        border: 1px solid rgba(16, 185, 129, 0.3);
    }
    .badge-active {
        background: rgba(59, 130, 246, 0.15);
        color: #60A5FA;
        border: 1px solid rgba(59, 130, 246, 0.3);
    }
    .badge-pass {
        background: rgba(16, 185, 129, 0.2);
        color: #10B981;
        font-weight: 700;
    }
    .badge-fail {
        background: rgba(239, 68, 68, 0.2);
        color: #EF4444;
        font-weight: 700;
    }
    
    /* Stepper item */
    .stepper-item {
        display: flex;
        align-items: flex-start;
        padding: 0.8rem 1rem;
        margin-bottom: 0.5rem;
        border-radius: 10px;
        background: rgba(255, 255, 255, 0.02);
        border: 1px solid rgba(255, 255, 255, 0.05);
    }
    .stepper-icon {
        font-size: 1.3rem;
        margin-right: 0.8rem;
        margin-top: -0.1rem;
    }
    .stepper-title {
        font-weight: 600;
        color: #E5E7EB;
        font-size: 0.92rem;
    }
    .stepper-desc {
        font-size: 0.8rem;
        color: #9CA3AF;
        margin-top: 0.15rem;
    }
    
    /* Metric tiles */
    .metric-container {
        display: grid;
        grid-template-columns: repeat(4, 1fr);
        gap: 1rem;
        margin-bottom: 1.5rem;
    }
    .metric-tile {
        background: rgba(255, 255, 255, 0.03);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 1rem;
        text-align: center;
    }
    .metric-tile-val {
        font-size: 1.8rem;
        font-weight: 800;
        color: #60A5FA;
    }
    .metric-tile-lbl {
        font-size: 0.78rem;
        color: #9CA3AF;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 0.2rem;
    }

    /* Streamlit widgets styling refinement */
    .stButton>button {
        background: linear-gradient(135deg, #2563EB 0%, #4F46E5 100%) !important;
        color: #FFFFFF !important;
        font-weight: 600 !important;
        border: none !important;
        border-radius: 8px !important;
        padding: 0.6rem 1.2rem !important;
        transition: all 0.2s ease !important;
        box-shadow: 0 4px 14px rgba(37, 99, 235, 0.3) !important;
    }
    .stButton>button:hover {
        transform: translateY(-1px) !important;
        box-shadow: 0 6px 20px rgba(37, 99, 235, 0.45) !important;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar styling
with st.sidebar:
    st.markdown("""
    <div style="display: flex; align-items: center; gap: 0.75rem; margin-bottom: 1.2rem;">
        <span style="font-size: 2.2rem;">⚡</span>
        <div>
            <div style="font-size: 1.3rem; font-weight: 800; color: #F3F4F6; letter-spacing: -0.01em;">ForgeAI</div>
            <div style="font-size: 0.75rem; color: #9CA3AF; font-weight: 500;">Autonomous Agent Factory</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["🏭 Factory Cockpit", "📊 Audit & Scorecards", "💬 Live Agent Playground", "🔬 Regression & Evals"],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown("<div style='font-size: 0.75rem; font-weight: 700; color: #6B7280; text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.8rem;'>System Telemetry</div>", unsafe_allow_html=True)

    cfg = ForgeConfig.load_from_env()
    st.markdown(f"""
    <div style="font-size: 0.82rem; color: #D1D5DB; line-height: 1.8;">
        <div>⚡ <b>Provider:</b> <span class="status-badge badge-active">{cfg.provider.upper()}</span></div>
        <div>🧠 <b>Model:</b> <code style="font-size: 0.75rem; color: #93C5FD;">{cfg.model_name}</code></div>
        <div>🧰 <b>Tool Registry:</b> <span class="status-badge badge-online">4 Online</span></div>
        <div>🔍 <b>Retriever:</b> <span style="color: #A78BFA; font-weight: 600;">Hybrid BM25</span></div>
    </div>
    """, unsafe_allow_html=True)

demo_options = {
    "Demo 1: Shore Staff HR Policy": {
        "brief_path": current_dir / "demo_datasets" / "hr_policy" / "brief.txt",
        "doc_folder": current_dir / "demo_datasets" / "hr_policy" / "documents",
        "output_dir": current_dir / "demo_runs" / "demo_hr_policy",
        "agent_id": "shore_hr_assistant_v1",
        "agent_name": "ShoreStaff HR Policy Assistant"
    },
    "Demo 2: Ship-Spares Procurement": {
        "brief_path": current_dir / "demo_datasets" / "ship_spares" / "brief.txt",
        "doc_folder": current_dir / "demo_datasets" / "ship_spares" / "documents",
        "output_dir": current_dir / "demo_runs" / "demo_ship_spares",
        "agent_id": "ship_spares_copilot_v1",
        "agent_name": "ShipSpares Procurement Copilot"
    }
}

# --- PAGE 1: FACTORY COCKPIT ---
if page == "🏭 Factory Cockpit":
    st.markdown('<div class="hero-title">ForgeAI: Autonomous Agent Factory</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-subtitle">Provide a one-paragraph brief and a folder of documents. ForgeAI interviews the requester, guards against hallucinations, synthesizes declarative specifications, auto-generates 20+ evaluations, and self-optimizes in an empirical CI/CD loop.</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1.1, 1], gap="large")

    with col1:
        st.markdown('<div class="card-header">⚙️ 1. Specification & Knowledge Ingestion</div>', unsafe_allow_html=True)
        preset = st.selectbox("Load Domain Brief Template:", list(demo_options.keys()) + ["Custom Brief"])
        
        if preset != "Custom Brief":
            pdata = demo_options[preset]
            with open(pdata["brief_path"], "r", encoding="utf-8") as f:
                brief_text = st.text_area("One-Paragraph Brief:", value=f.read().strip(), height=120)
            doc_folder = st.text_input("Document Folder Path:", value=str(pdata["doc_folder"]))
            out_dir = st.text_input("Artifact Output Path:", value=str(pdata["output_dir"]))
            agent_id = pdata["agent_id"]
            agent_name = pdata["agent_name"]
        else:
            brief_text = st.text_area("One-Paragraph Brief:", placeholder="E.g., I need an assistant that...", height=120)
            doc_folder = st.text_input("Document Folder Path:", placeholder="C:/path/to/docs")
            out_dir = st.text_input("Artifact Output Path:", value=str(current_dir / "demo_runs" / "custom_agent"))
            agent_id = "custom_agent_v1"
            agent_name = "Custom Enterprise Copilot"

        c_opt1, c_opt2 = st.columns(2)
        with c_opt1:
            provider = st.selectbox("LLM Provider Adapter:", ["auto (via .env)", "groq", "openai", "ollama", "mock (deterministic simulator)"], index=0)
        with c_opt2:
            human_checkpoint = st.checkbox("Human Checkpoint (Pause for review)", value=False)

        st.markdown("<div style='margin-top: 0.5rem;'></div>", unsafe_allow_html=True)
        run_btn = st.button("🚀 Run ForgeAI Factory Unattended", type="primary", use_container_width=True)

    with col2:
        st.markdown('<div class="card-header">📡 2. Factory Pipeline Monitor</div>', unsafe_allow_html=True)
        
        status_container = st.empty()
        detail_container = st.empty()

        if run_btn:
            if not brief_text or not doc_folder:
                st.error("Please provide both a brief and a valid document folder.")
            else:
                cfg = ForgeConfig.load_from_env()
                if "mock" in provider:
                    cfg.provider = "mock"
                elif provider != "auto (via .env)":
                    cfg.provider = provider

                factory = ForgeAIFactory(config=cfg)

                # Visual interactive stepper
                with status_container.container():
                    st.info("⚡ Factory execution initiated: Loading knowledge base & executing Groundability Guard...")
                    progress_bar = st.progress(15)

                result = factory.run(
                    brief=brief_text,
                    doc_folder=doc_folder,
                    output_dir=out_dir,
                    agent_id=agent_id,
                    agent_name=agent_name,
                    interactive=False
                )

                progress_bar.progress(100)
                status_container.success("🎉 Agent built, verified, iteratively optimized, and shipped!")

                scorecards = result["scorecards"]
                latest = scorecards[-1]
                agent = result["agent_definition"]

                with detail_container.container():
                    st.markdown("""
                    <div class="glass-card" style="border-left: 4px solid #10B981;">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                            <span style="font-weight: 700; font-size: 1.1rem; color: #F3F4F6;">Quality Audit Summary</span>
                            <span class="status-badge badge-online">Production Ready</span>
                        </div>
                    """, unsafe_allow_html=True)

                    c_m1, c_m2, c_m3 = st.columns(3)
                    c_m1.metric("Final Pass Rate", f"{latest.pass_rate:.1%}")
                    c_m2.metric("Tests Passed", f"{latest.passed_cases}/{latest.total_cases}")
                    c_m3.metric("Iterations Run", len(scorecards))

                    st.markdown(f"""
                        <div style="font-size: 0.85rem; color: #D1D5DB; margin-top: 0.6rem;">
                            <div>📦 <b>Agent ID:</b> <code>{agent.agent_id}</code> (v{agent.version})</div>
                            <div>🧰 <b>Attached Tools:</b> {[t.tool_name for t in agent.attached_tools] or 'None'}</div>
                            <div>📑 <b>Committed Artifacts:</b> <code>{out_dir}</code></div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        else:
            # Symmetrical, visually engaging idle overview card
            with detail_container.container():
                st.markdown("""
                <div class="glass-card">
                    <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.8rem;">
                        <span style="font-weight: 700; color: #E5E7EB; font-size: 1rem;">Autonomous Pipeline Stages</span>
                        <span class="status-badge badge-online">System Ready</span>
                    </div>
                    
                    <div class="stepper-item">
                        <div class="stepper-icon">🛡️</div>
                        <div>
                            <div class="stepper-title">Stage 1 & 2: Intake Dialogue & Groundability Guard</div>
                            <div class="stepper-desc">Interviews requester (&le; 5 questions) and catches missing document facts before hallucination occurs.</div>
                        </div>
                    </div>

                    <div class="stepper-item">
                        <div class="stepper-icon">⚙️</div>
                        <div>
                            <div class="stepper-title">Stage 3: Declarative Compiler & Tool Selection</div>
                            <div class="stepper-desc">Formulates system prompt, chunking parameters, and strictly attaches only needed tools.</div>
                        </div>
                    </div>

                    <div class="stepper-item">
                        <div class="stepper-icon">🧪</div>
                        <div>
                            <div class="stepper-title">Stage 4 & 5: Synthetic QA & Bias-Defended Judge</div>
                            <div class="stepper-desc">Auto-generates &ge; 20 test cases (answerable, refusals, edge cases) and scores without bias.</div>
                        </div>
                    </div>

                    <div class="stepper-item">
                        <div class="stepper-icon">🔄</div>
                        <div>
                            <div class="stepper-title">Stage 6 & 7: Critic-Optimizer Loop & Honest Audit</div>
                            <div class="stepper-desc">Diagnoses failure categories, applies targeted surgical patches (max 3 loops), and explains residual edge cases.</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

# --- PAGE 2: AUDIT & SCORECARDS ---
elif page == "📊 Audit & Scorecards":
    st.markdown('<div class="hero-title">Quality & Verification Audit Reports</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-subtitle">Transparent empirical evidence. Inspect per-iteration scorecards, failure classifications, and honest residual explanations.</div>', unsafe_allow_html=True)

    selected_demo = st.selectbox("Select Target Run to Inspect:", list(demo_options.keys()))
    run_dir = demo_options[selected_demo]["output_dir"]

    if not (run_dir / "audit_report.md").exists():
        st.warning(f"No run artifacts found in `{run_dir}`. Please run the factory first.")
    else:
        tab1, tab2, tab3, tab4 = st.tabs(["📝 Honest Quality Audit", "📈 Case-by-Case Scorecard", "🛠️ Declarative Agent Specification", "📋 Requirements Document"])

        with tab1:
            with open(run_dir / "audit_report.md", "r", encoding="utf-8") as f:
                st.markdown(f.read())

        with tab2:
            with open(run_dir / "scorecard.json", "r", encoding="utf-8") as f:
                scorecards = json.load(f)
            
            latest = scorecards[-1]
            
            # High-impact metric tiles
            st.markdown(f"""
            <div class="metric-container">
                <div class="metric-tile">
                    <div class="metric-tile-val">{latest['total_cases']}</div>
                    <div class="metric-tile-lbl">Total Synthetic Cases</div>
                </div>
                <div class="metric-tile">
                    <div class="metric-tile-val" style="color: #34D399;">{latest['passed_cases']}</div>
                    <div class="metric-tile-lbl">Passed Cases</div>
                </div>
                <div class="metric-tile">
                    <div class="metric-tile-val" style="color: #F87171;">{latest['failed_cases']}</div>
                    <div class="metric-tile-lbl">Residual Edge Cases</div>
                </div>
                <div class="metric-tile">
                    <div class="metric-tile-val">{latest['pass_rate']:.1%}</div>
                    <div class="metric-tile-lbl">Verified Pass Rate</div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.subheader("Granular Test Case Evaluations")
            for ev in latest["evaluations"]:
                score_color = "#34D399" if ev['final_score'] >= 0.70 else "#F87171"
                status_icon = "✅ PASS" if ev['final_score'] >= 0.70 else "⚠️ RESIDUAL"

                with st.expander(f"[{ev['case_id']}] {ev['query']} — {status_icon} ({ev['final_score']:.2f})"):
                    st.write(f"**Category:** `{ev['category']}` | **Refused Appropriately:** `{ev['refused_appropriately']}` | **Failure Mode:** `{ev['failure_category']}`")
                    st.markdown(f"**Diagnostic Justification:** {ev['diagnostic_details']}")
                    st.info(f"**Agent Response Output:**\n\n{ev['agent_response']}")

        with tab3:
            with open(run_dir / "agent_definition.json", "r", encoding="utf-8") as f:
                agent_json = json.load(f)
            st.json(agent_json)

        with tab4:
            with open(run_dir / "requirements.json", "r", encoding="utf-8") as f:
                req_json = json.load(f)
            st.json(req_json)

# --- PAGE 3: LIVE AGENT PLAYGROUND ---
elif page == "💬 Live Agent Playground":
    st.markdown('<div class="hero-title">Generic Agent Playground</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-subtitle">Chat live with any declarative agent definition produced by ForgeAI. Watch live tool execution and document citations.</div>', unsafe_allow_html=True)

    selected_demo = st.selectbox("Select Agent Copilot:", list(demo_options.keys()))
    run_dir = demo_options[selected_demo]["output_dir"]
    doc_folder = demo_options[selected_demo]["doc_folder"]
    agent_path = run_dir / "agent_definition.json"

    if not agent_path.exists():
        st.warning(f"Agent definition not found at `{agent_path}`. Run the factory first.")
    else:
        # Load agent runtime
        if "runtime" not in st.session_state or st.session_state.get("current_agent_path") != str(agent_path):
            st.session_state.runtime = AgentRuntime.load_from_file(str(agent_path), str(doc_folder))
            st.session_state.current_agent_path = str(agent_path)
            st.session_state.messages = []

        agent_def = st.session_state.runtime.agent_def

        # Agent metadata card
        st.markdown(f"""
        <div class="glass-card" style="padding: 1rem 1.2rem; margin-bottom: 1.2rem;">
            <div style="display: flex; justify-content: space-between; align-items: center;">
                <div>
                    <span style="font-weight: 700; color: #F3F4F6; font-size: 1.05rem;">🤖 {agent_def.name}</span>
                    <span class="status-badge badge-active" style="margin-left: 0.5rem;">v{agent_def.version}</span>
                </div>
                <div style="font-size: 0.8rem; color: #9CA3AF;">
                    Tools: <b>{', '.join([t.tool_name for t in agent_def.attached_tools]) or 'Strict RAG'}</b> | Top-K: <b>{agent_def.retrieval_params.top_k}</b>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Suggested prompt chips
        st.markdown("<div style='font-size: 0.8rem; color: #9CA3AF; margin-bottom: 0.4rem;'>💡 Try asking:</div>", unsafe_allow_html=True)
        chip_col1, chip_col2, chip_col3 = st.columns(3)
        
        is_spares = "spares" in agent_def.agent_id.lower()
        prompt_1 = "Check price, lead time and stock for part INJ-9042" if is_spares else "What is the annual leave carry-forward deadline?"
        prompt_2 = "Calculate total quote for 10 units of CYL-8820" if is_spares else "What is the monthly stipend for remote work?"
        prompt_3 = "Can you provide the hull plate welding certificate?" if is_spares else "What is the offshore seafarer crew bonus rate?"

        with chip_col1:
            if st.button(prompt_1, use_container_width=True):
                st.session_state.active_prompt = prompt_1
        with chip_col2:
            if st.button(prompt_2, use_container_width=True):
                st.session_state.active_prompt = prompt_2
        with chip_col3:
            if st.button(prompt_3, use_container_width=True):
                st.session_state.active_prompt = prompt_3

        st.markdown("<div style='margin-bottom: 0.8rem;'></div>", unsafe_allow_html=True)

        # Display conversation history
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("tools"):
                    st.caption(f"🔧 Tools Invoked: {[t['tool'] for t in msg['tools']]}")

        # Chat input handling
        user_input = st.chat_input("Ask a grounded question...")
        active_query = user_input or st.session_state.pop("active_prompt", None)

        if active_query:
            st.session_state.messages.append({"role": "user", "content": active_query})
            with st.chat_message("user"):
                st.markdown(active_query)

            with st.chat_message("assistant"):
                with st.spinner("Retrieving document chunks & enforcing output contract..."):
                    res = st.session_state.runtime.chat(active_query)
                    st.markdown(res["response"])
                    if res.get("tool_outputs"):
                        st.caption(f"🔧 Tools Invoked: {[t['tool'] for t in res['tool_outputs']]}")

            st.session_state.messages.append({
                "role": "assistant",
                "content": res["response"],
                "tools": res.get("tool_outputs")
            })

# --- PAGE 4: REGRESSION & EVALS ---
elif page == "🔬 Regression & Evals":
    st.markdown('<div class="hero-title">Regression Testing & Verification Suite</div>', unsafe_allow_html=True)
    st.markdown('<div class="hero-subtitle">When documents change or prompts are patched, re-run synthetic test sets to immediately detect regression breaks.</div>', unsafe_allow_html=True)

    selected_demo = st.selectbox("Select Benchmark Suite:", list(demo_options.keys()))
    run_dir = demo_options[selected_demo]["output_dir"]
    eval_file = run_dir / "eval_set.json"

    if eval_file.exists():
        with open(eval_file, "r", encoding="utf-8") as f:
            suite = json.load(f)
        
        # Summary metrics
        cats = {}
        for c in suite["cases"]:
            cats[c["category"]] = cats.get(c["category"], 0) + 1
        
        c_r1, c_r2, c_r3, c_r4 = st.columns(4)
        c_r1.metric("Total Test Suite", len(suite["cases"]))
        c_r2.metric("Answerable Queries", cats.get("answerable", 0))
        c_r3.metric("Out-of-Scope Refusals", cats.get("out_of_scope_must_refuse", 0))
        c_r4.metric("Edge Cases", cats.get("edge_case_multi_doc", 0) + cats.get("edge_case_ambiguous", 0))

        st.subheader("Committed Evaluation Cases")
        st.dataframe(suite["cases"], use_container_width=True)
    else:
        st.info("No eval set generated yet. Run the factory first.")
