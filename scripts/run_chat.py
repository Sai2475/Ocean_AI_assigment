import sys
import argparse
from pathlib import Path

# Add project root to path
root_dir = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(root_dir))

from forgeai.runner.cli import run_interactive_chat

def main():
    parser = argparse.ArgumentParser(description="ForgeAI Chat Runner")
    parser.add_argument("--agent-path", required=True, help="Path to declarative agent_definition.json")
    parser.add_argument("--doc-folder", required=True, help="Path to folder containing source documents")
    args = parser.parse_args()

    run_interactive_chat(args.agent_path, args.doc_folder)

if __name__ == "__main__":
    main()
