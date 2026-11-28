import os
import sys
import json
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
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS styling
st.markdown("""
<style>
    .main-header { font-size: 2.2rem; font-weight: 700; color: #1E3A8A; margin-bottom: 0.2rem; }
    .sub-header { font-size: 1.1rem; color: #4B5563; margin-bottom: 1.5rem; }
    .metric-card { background-color: #F3F4F6; padding: 1rem; border-radius: 8px; border-left: 4px solid #3B82F6; }
    .badge-pass { background-color: #DEF7EC; color: #03543F; padding: 0.2rem 0.6rem; border-radius: 4px; font-weight: 600; }
    .badge-fail { background-color: #FDE8E8; color: #9B1C1C; padding: 0.2rem 0.6rem; border-radius: 4px; font-weight: 600; }
</style>
""", unsafe_allow_html=True)

st.sidebar.image("https://img.icons8.com/fluency/96/artificial-intelligence.png", width=64)
st.sidebar.title("ForgeAI Navigator")
page = st.sidebar.radio(
    "Select Stage / View:",
    ["🏭 Factory Cockpit", "📊 Audit & Scorecards", "💬 Live Agent Playground", "🔬 Regression & Evals"]
)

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
    st.markdown('<div class="main-header">ForgeAI: Autonomous Agent Factory</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Takes a 1-paragraph brief + documents, and autonomously generates, tests, and optimizes a production-ready agent.</div>', unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])

    with col1:
        st.subheader("1. Configuration & Input")
        preset = st.selectbox("Load Domain Brief Preset:", list(demo_options.keys()) + ["Custom Brief"])
        
        if preset != "Custom Brief":
            pdata = demo_options[preset]
            with open(pdata["brief_path"], "r", encoding="utf-8") as f:
                brief_text = st.text_area("One-Paragraph Brief:", value=f.read().strip(), height=110)
            doc_folder = st.text_input("Document Folder Path:", value=str(pdata["doc_folder"]))
            out_dir = st.text_input("Artifact Output Path:", value=str(pdata["output_dir"]))
            agent_id = pdata["agent_id"]
            agent_name = pdata["agent_name"]
        else:
            brief_text = st.text_area("One-Paragraph Brief:", placeholder="Describe the assistant you need...", height=110)
            doc_folder = st.text_input("Document Folder Path:", placeholder="C:/path/to/docs")
            out_dir = st.text_input("Artifact Output Path:", value=str(current_dir / "demo_runs" / "custom_agent"))
            agent_id = "custom_agent_v1"
            agent_name = "Custom Enterprise Copilot"

        human_checkpoint = st.checkbox("Enable Human Checkpoint (Review requirements before build)", value=False)
        provider = st.selectbox("LLM Provider Adapter:", ["auto", "mock (deterministic simulator)", "openai", "groq", "ollama"], index=0)

        run_btn = st.button("🚀 Run ForgeAI Factory Unattended", type="primary", use_container_width=True)

    with col2:
        st.subheader("2. Factory Progress Monitor")
        status_box = st.empty()
        log_box = st.empty()

        if run_btn:
            if not brief_text or not doc_folder:
                st.error("Please provide both a brief and a valid document folder.")
            else:
                cfg = ForgeConfig.load_from_env()
                if "mock" in provider:
                    cfg.provider = "mock"
                elif provider != "auto":
                    cfg.provider = provider

                factory = ForgeAIFactory(config=cfg)

                status_box.info("Stage 1/7: Ingesting Documents & Running Groundability Guard...")
                with st.spinner("Executing autonomous build & eval cycle..."):
                    result = factory.run(
                        brief=brief_text,
                        doc_folder=doc_folder,
                        output_dir=out_dir,
                        agent_id=agent_id,
                        agent_name=agent_name,
                        interactive=False
                    )

                status_box.success("🎉 Agent built, tested, optimized, and packaged successfully!")
                
                # Display quick scorecard
                scorecards = result["scorecards"]
                final_card = scorecards[-1]
                st.metric("Final Verified Pass Rate", f"{final_card.pass_rate:.1%}", f"{final_card.passed_cases}/{final_card.total_cases} test cases")
                
                agent = result["agent_definition"]
                st.write(f"**Agent Generated:** `{agent.name}` (v{agent.version})")
                st.write(f"**Tools Attached:** `{[t.tool_name for t in agent.attached_tools] or 'None'}`")
                st.write(f"**Artifacts Written To:** `{out_dir}`")

# --- PAGE 2: AUDIT & SCORECARDS ---
elif page == "📊 Audit & Scorecards":
    st.markdown('<div class="main-header">Quality & Verification Audit Reports</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Honest, bias-defended scorecards across iterations with residual failure diagnostics.</div>', unsafe_allow_html=True)

    selected_demo = st.selectbox("Select Generated Demo Run:", list(demo_options.keys()))
    run_dir = demo_options[selected_demo]["output_dir"]

    if not (run_dir / "audit_report.md").exists():
        st.warning(f"No run artifacts found in `{run_dir}`. Please run the factory first.")
    else:
        tab1, tab2, tab3, tab4 = st.tabs(["📝 Audit Report", "📈 Scorecard Breakdown", "🛠️ Declarative Agent Spec", "📋 Requirements"])

        with tab1:
            with open(run_dir / "audit_report.md", "r", encoding="utf-8") as f:
                st.markdown(f.read())

        with tab2:
            with open(run_dir / "scorecard.json", "r", encoding="utf-8") as f:
                scorecards = json.load(f)
            
            latest = scorecards[-1]
            c1, c2, c3, c4 = st.columns(4)
            c1.metric("Total Test Cases", latest["total_cases"])
            c2.metric("Passed Cases", latest["passed_cases"])
            c3.metric("Failed Cases", latest["failed_cases"])
            c4.metric("Verified Pass Rate", f"{latest['pass_rate']:.1%}")

            st.subheader("Case-by-Case Evaluation")
            for ev in latest["evaluations"]:
                with st.expander(f"{'✅' if ev['final_score'] >= 0.70 else '❌'} [{ev['case_id']}] {ev['query']}"):
                    st.write(f"**Category:** `{ev['category']}` | **Score:** `{ev['final_score']:.2f}` | **Refused Appropriately:** `{ev['refused_appropriately']}`")
                    st.write(f"**Failure Category:** `{ev['failure_category']}`")
                    st.write(f"**Diagnostic Details:** {ev['diagnostic_details']}")
                    st.info(f"**Agent Response:**\n{ev['agent_response']}")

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
    st.markdown('<div class="main-header">Generic Agent Chat Playground</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Chat live with any declarative agent definition produced by ForgeAI.</div>', unsafe_allow_html=True)

    selected_demo = st.selectbox("Select Agent to Chat With:", list(demo_options.keys()))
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

        st.info(
            f"**Loaded Agent:** {agent_def.name} (v{agent_def.version})\n"
            f"- **Attached Tools:** {', '.join([t.tool_name for t in agent_def.attached_tools]) or 'None (Strict RAG)'}\n"
            f"- **Retrieval:** {agent_def.retrieval_params.metric} (Top-K: {agent_def.retrieval_params.top_k})"
        )

        # Display chat messages
        for msg in st.session_state.messages:
            with st.chat_message(msg["role"]):
                st.markdown(msg["content"])
                if msg.get("tools"):
                    st.caption(f"🔧 Tools Used: {[t['tool'] for t in msg['tools']]}")

        # Chat input
        if prompt := st.chat_input("Ask a question based on the agent's knowledge base..."):
            st.session_state.messages.append({"role": "user", "content": prompt})
            with st.chat_message("user"):
                st.markdown(prompt)

            with st.chat_message("assistant"):
                with st.spinner("Retrieving knowledge and citing sources..."):
                    res = st.session_state.runtime.chat(prompt)
                    st.markdown(res["response"])
                    if res.get("tool_outputs"):
                        st.caption(f"🔧 Tools Used: {[t['tool'] for t in res['tool_outputs']]}")

            st.session_state.messages.append({
                "role": "assistant",
                "content": res["response"],
                "tools": res.get("tool_outputs")
            })

# --- PAGE 4: REGRESSION & EVALS ---
elif page == "🔬 Regression & Evals":
    st.markdown('<div class="main-header">Regression Testing & Verification Suite</div>', unsafe_allow_html=True)
    st.markdown('<div class="sub-header">Re-run test suites across regenerated agents or altered documents to detect regressions.</div>', unsafe_allow_html=True)

    selected_demo = st.selectbox("Select Test Suite:", list(demo_options.keys()))
    run_dir = demo_options[selected_demo]["output_dir"]
    eval_file = run_dir / "eval_set.json"

    if eval_file.exists():
        with open(eval_file, "r", encoding="utf-8") as f:
            suite = json.load(f)
        
        st.write(f"**Domain:** `{suite['domain']}` | **Test Count:** `{len(suite['cases'])}` cases")
        
        # Breakdown by category
        cats = {}
        for c in suite["cases"]:
            cats[c["category"]] = cats.get(c["category"], 0) + 1
        st.write("**Category Distribution:**", cats)

        st.dataframe(suite["cases"])
    else:
        st.info("No eval set generated yet. Run the factory first.")
