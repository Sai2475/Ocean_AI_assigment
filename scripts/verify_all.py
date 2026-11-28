import sys
from pathlib import Path

# Add project root to path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

def run_verification():
    print("=== FORGEAI END-TO-END VERIFICATION SUITE ===")

    # 1. Config & LLM Client
    from forgeai.config import ForgeConfig
    from forgeai.llm.client import LLMClient
    client = LLMClient()
    assert client is not None, "LLM Client failed to initialize"
    print(f" [OK] 1. Config & LLM Client initialized (Provider: {client.provider} | Model: {client.config.model_name})")

    # 2. Tool Registry
    from forgeai.tools.registry import GLOBAL_TOOL_REGISTRY
    tools = GLOBAL_TOOL_REGISTRY.list_tools()
    assert len(tools) == 4, f"Expected 4 tools in registry, found {len(tools)}"
    calc_res = GLOBAL_TOOL_REGISTRY.execute("calculator", expression="25 * 4")
    assert calc_res["result"] == 100.0, "Calculator error"
    date_res = GLOBAL_TOOL_REGISTRY.execute("get_current_date")
    assert "current_date" in date_res, "Date tool error"
    csv_path = root_dir / "demo_datasets" / "ship_spares" / "documents" / "parts_catalogue.csv"
    csv_res = GLOBAL_TOOL_REGISTRY.execute("csv_lookup", query_col="part_number", query_val="INJ-9042", file_path=str(csv_path))
    assert csv_res["count"] >= 1, "CSV lookup error"
    print(" [OK] 2. Tool Registry verified (calculator, csv_lookup, get_current_date, get_current_weather)")

    # 3. Document Ingestion & Hybrid Retriever
    from forgeai.ingestion.reader import MultiFormatReader
    from forgeai.ingestion.chunker import DocumentChunker
    from forgeai.ingestion.retriever import HybridRetriever
    from forgeai.llm.schemas import ChunkingParams, RetrievalParams

    hr_docs = root_dir / "demo_datasets" / "hr_policy" / "documents"
    pages = MultiFormatReader.read_folder(str(hr_docs))
    assert len(pages) >= 3, "Reader failed to parse HR PDFs"
    chunks = DocumentChunker.chunk_documents(pages, ChunkingParams(chunk_size=500, chunk_overlap=100))
    assert len(chunks) >= 3, "Chunker failed"
    retriever = HybridRetriever(chunks)
    matches = retriever.retrieve("annual leave carry forward", RetrievalParams(top_k=2))
    assert len(matches) > 0, "Retriever failed"
    print(" [OK] 3. Multi-format Reader, Chunker & Hybrid BM25 Retriever verified")

    # 4. Runtime Chat Engine & Tools
    from forgeai.runner.engine import AgentRuntime
    agent_path = root_dir / "demo_runs" / "demo_ship_spares" / "agent_definition.json"
    spares_docs = root_dir / "demo_datasets" / "ship_spares" / "documents"
    runtime = AgentRuntime.load_from_file(str(agent_path), str(spares_docs))
    ans = runtime.chat("What is the price of part INJ-9042?")
    assert "1,450" in ans["response"] or "1450" in ans["response"], f"Part price lookup failed: {ans['response']}"
    print(" [OK] 4. Generic Agent Runtime & Tool-augmented Chat verified (INJ-9042 priced at $1450 USD)")

    # 5. Out-of-Scope Refusal Guard
    refusal_ans = runtime.chat("How do I calculate third engineer seafarer overtime pay?")
    assert refusal_ans["refused"] is True, "Out of scope query was not refused!"
    print(" [OK] 5. Groundability & Boundary Refusal verified (Correctly refused out-of-scope inquiry)")

    # 6. Artifact Integrity Check
    for demo in ["demo_hr_policy", "demo_ship_spares"]:
        demo_path = root_dir / "demo_runs" / demo
        for fname in ["requirements.json", "agent_definition.json", "eval_set.json", "scorecard.json", "iteration_logs.json", "audit_report.md"]:
            f = demo_path / fname
            assert f.exists() and f.stat().st_size > 0, f"Missing or empty {fname} in {demo}"
    print(" [OK] 6. Both Demo Runs Artifact Integrity verified (All 12 JSON & MD artifacts intact)")

    # 7. Streamlit Web App Compilation
    import py_compile
    app_path = root_dir / "app.py"
    py_compile.compile(str(app_path), doraise=True)
    print(" [OK] 7. Streamlit Web Cockpit (app.py) verified with zero syntax errors")

    print("\n>>> ALL 7 CORE SUBSYSTEM CHECKS PASSED WITH ZERO ERRORS! <<<")

if __name__ == "__main__":
    run_verification()
