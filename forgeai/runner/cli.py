import sys
import argparse
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from forgeai.runner.engine import AgentRuntime

console = Console()

def run_interactive_chat(agent_json_path: str, doc_folder: str):
    console.print(Panel.fit(
        f"[bold cyan]ForgeAI Generic Chat Runner[/bold cyan]\n"
        f"Loading Agent: [yellow]{agent_json_path}[/yellow]\n"
        f"Document Knowledge Base: [green]{doc_folder}[/green]",
        border_style="cyan"
    ))

    try:
        runtime = AgentRuntime.load_from_file(agent_json_path, doc_folder)
    except Exception as e:
        console.print(f"[bold red]Failed to load agent runtime: {e}[/bold red]")
        sys.exit(1)

    console.print(f"\n[bold green]Loaded Agent:[/bold green] {runtime.agent_def.name} (v{runtime.agent_def.version})")
    console.print(f"[dim]Description: {runtime.agent_def.description}[/dim]")
    console.print(f"[dim]Attached Tools: {', '.join([t.tool_name for t in runtime.agent_def.attached_tools]) or 'None'}[/dim]\n")
    console.print("[bold yellow]Type your questions below. Type 'exit' or 'quit' to terminate.[/bold yellow]\n")

    while True:
        try:
            query = console.input("[bold blue]User > [/bold blue]").strip()
            if not query:
                continue
            if query.lower() in ["exit", "quit"]:
                console.print("[dim]Exiting chat session. Goodbye![/dim]")
                break

            result = runtime.chat(query)
            console.print("\n[bold magenta]Agent Response:[/bold magenta]")
            console.print(Markdown(result["response"]))

            if result.get("tool_outputs"):
                console.print(f"[dim](Tools Executed: {[t['tool'] for t in result['tool_outputs']]})[/dim]")
            console.print()

        except (KeyboardInterrupt, EOFError):
            console.print("\n[dim]Session terminated.[/dim]")
            break

def main():
    parser = argparse.ArgumentParser(description="ForgeAI Chat Runner")
    parser.add_argument("--agent-path", required=True, help="Path to declarative agent_definition.json")
    parser.add_argument("--doc-folder", required=True, help="Path to folder containing source documents")
    args = parser.parse_args()

    run_interactive_chat(args.agent_path, args.doc_folder)

if __name__ == "__main__":
    main()
