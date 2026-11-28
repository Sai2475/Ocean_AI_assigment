import sys
import argparse
from pathlib import Path

# Add project root to path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from forgeai.factory import ForgeAIFactory
from forgeai.config import ForgeConfig

def main():
    parser = argparse.ArgumentParser(description="ForgeAI: Autonomous Agent Factory")
    parser.add_argument("--brief", help="Raw brief text string")
    parser.add_argument("--brief-file", help="Path to text file containing one-paragraph brief")
    parser.add_argument("--doc-folder", required=True, help="Folder containing source documents")
    parser.add_argument("--output-dir", required=True, help="Directory to save generated artifacts")
    parser.add_argument("--agent-id", default="custom_agent_v1", help="Unique ID for generated agent")
    parser.add_argument("--agent-name", default="Custom Policy Assistant", help="Human-readable name")
    parser.add_argument("--interactive", action="store_true", help="Enable interactive CLI clarifying interview")
    parser.add_argument("--provider", default="auto", help="LLM Provider: auto, openai, groq, ollama, mock")
    parser.add_argument("--max-iterations", type=int, default=3, help="Max optimizer iterations (<= 3)")
    args = parser.parse_args()

    brief_text = ""
    if args.brief:
        brief_text = args.brief
    elif args.brief_file:
        with open(args.brief_file, "r", encoding="utf-8") as f:
            brief_text = f.read().strip()
    else:
        print("[Error] Either --brief or --brief-file must be provided.")
        sys.exit(1)

    config = ForgeConfig.load_from_env()
    if args.provider != "auto":
        config.provider = args.provider
    config.max_optimizer_iterations = min(args.max_iterations, 3)

    factory = ForgeAIFactory(config=config)
    factory.run(
        brief=brief_text,
        doc_folder=args.doc_folder,
        output_dir=args.output_dir,
        agent_id=args.agent_id,
        agent_name=args.agent_name,
        interactive=args.interactive
    )

if __name__ == "__main__":
    main()
