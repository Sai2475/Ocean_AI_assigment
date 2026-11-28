import os
import json
import time
from pathlib import Path
from typing import Dict, Any, List, Optional
from rich.console import Console
from rich.panel import Panel
from rich.table import Table

from forgeai.config import ForgeConfig, DEFAULT_CONFIG
from forgeai.llm.client import LLMClient
from forgeai.llm.schemas import (
    RequirementsDoc, AgentDefinition, EvalSuite, IterationScorecard,
    IterationLog, HonestAuditReport
)
from forgeai.ingestion.reader import MultiFormatReader, DocumentPage
from forgeai.pipeline.intake import IntakeInterviewer
from forgeai.pipeline.guard import GroundabilityGuard
from forgeai.pipeline.generator import AgentGenerator
from forgeai.pipeline.eval_gen import EvalGenerator
from forgeai.pipeline.judge import HybridJudge
from forgeai.pipeline.optimizer import CriticOptimizer
from forgeai.pipeline.reporter import HonestReporter
from forgeai.runner.engine import AgentRuntime

console = Console()

class ForgeAIFactory:
    def __init__(self, config: Optional[ForgeConfig] = None):
        self.config = config or DEFAULT_CONFIG
        self.llm = LLMClient(self.config)

        self.interviewer = IntakeInterviewer(self.llm)
        self.guard = GroundabilityGuard(self.llm)
        self.generator = AgentGenerator(self.llm)
        self.eval_gen = EvalGenerator(self.llm)
        self.judge = HybridJudge(self.llm)
        self.optimizer = CriticOptimizer(self.llm)

    def run(
        self,
        brief: str,
        doc_folder: str,
        output_dir: str,
        agent_id: str,
        agent_name: str,
        interactive: bool = False
    ) -> Dict[str, Any]:
        """
        Executes the autonomous agent factory loop end-to-end.
        """
        out_path = Path(output_dir)
        out_path.mkdir(parents=True, exist_ok=True)

        console.print(Panel.fit(
            f"[bold cyan]ForgeAI: The Agent That Builds Agents[/bold cyan]\n"
            f"Target Agent: [bold yellow]{agent_name}[/bold yellow] ({agent_id})\n"
            f"Knowledge Base: [green]{doc_folder}[/green]\n"
            f"Output Artifacts: [magenta]{output_dir}[/magenta]",
            border_style="cyan"
        ))

        # --- STEP 1: Ingest Documents ---
        console.print("\n[bold]1. Document Ingestion...[/bold]")
        doc_pages: List[DocumentPage] = MultiFormatReader.read_folder(doc_folder)
        console.print(f"   Indexed {len(doc_pages)} pages/chunks across {len(set(p.doc_name for p in doc_pages))} document files.")

        # --- STEP 2: Groundability Guard (Req 2) ---
        console.print("\n[bold]2. Groundability Guard Verification (Req 2)...[/bold]")
        gaps = self.guard.inspect_and_guard(brief, doc_pages)
        if gaps:
            for g in gaps:
                console.print(f"   [bold red]FLAGGED GAP:[/bold red] {g.topic} -> {g.issue}")
        else:
            console.print("   [green]No critical groundability gaps detected.[/green]")

        # --- STEP 3: Intake Interviewer (Req 1) ---
        console.print("\n[bold]3. Intake Interviewer (Req 1)...[/bold]")
        questions = self.interviewer.generate_clarifying_questions(brief, doc_pages, max_questions=self.config.max_clarifying_questions)
        if interactive:
            qa_pairs = self.interviewer.run_cli_dialogue(questions)
        else:
            qa_pairs = [{"question": q.question, "answer": f"Standard operational compliance and high grounding. ({q.rationale})"} for q in questions]
            console.print(f"   Generated {len(questions)} clarifying questions (applied autonomous alignment).")

        requirements: RequirementsDoc = self.interviewer.build_requirements_doc(brief, doc_pages, gaps, qa_pairs)
        self._save_json(requirements.model_dump(), out_path / "requirements.json")
        console.print("   [green]Committed requirements.json[/green]")

        # --- STEP 4: Agent Generator (Req 3) ---
        console.print("\n[bold]4. Declarative Agent Generation (Req 3)...[/bold]")
        agent_def: AgentDefinition = self.generator.generate_agent_definition(requirements, doc_pages, agent_id, agent_name)
        console.print(f"   Initial Agent Spec (v{agent_def.version}): Tools attached: {[t.tool_name for t in agent_def.attached_tools] or 'None'}")
        console.print(f"   Chunking: {agent_def.chunking_params.strategy} ({agent_def.chunking_params.chunk_size}c) | Retrieval: top_k={agent_def.retrieval_params.top_k}")

        # --- STEP 5: Eval Generator (Req 4) ---
        console.print("\n[bold]5. Synthetic Eval Suite Generation (Req 4)...[/bold]")
        eval_suite: EvalSuite = self.eval_gen.generate_eval_suite(requirements, doc_pages, domain_name=agent_name, min_cases=self.config.min_eval_cases)
        self._save_json(eval_suite.model_dump(), out_path / "eval_set.json")
        console.print(f"   Synthesized {len(eval_suite.cases)} benchmark test cases. Committed eval_set.json")

        # --- STEP 6: Iterative Critic-Optimizer Loop (Req 5 & 6) ---
        console.print("\n[bold]6. Critic-Optimizer Iteration Loop (Req 5 & 6)...[/bold]")
        scorecards: List[IterationScorecard] = []
        iteration_logs: List[IterationLog] = []

        current_agent = agent_def
        for iter_num in range(1, self.config.max_optimizer_iterations + 1):
            console.print(f"\n[cyan]=== Starting Iteration {iter_num}/{self.config.max_optimizer_iterations} ===[/cyan]")
            
            # Spin up runtime with current agent spec
            runtime = AgentRuntime(agent_def=current_agent, doc_folder=doc_folder, llm_client=self.llm)

            # Run evals
            evaluations = []
            total_cases = len(eval_suite.cases)
            for idx, case in enumerate(eval_suite.cases, 1):
                chat_res = runtime.chat(case.query)
                eval_res = self.judge.evaluate_case(case, chat_res["response"], chat_res["retrieved_chunks"])
                evaluations.append(eval_res)
                console.print(f"     [{idx}/{total_cases}] Evaluated {case.case_id} ({case.category}) -> Score: {eval_res.final_score:.2f}")
                time.sleep(0.4)

            scorecard = self.judge.compute_scorecard(evaluations, iteration=iter_num)
            scorecards.append(scorecard)

            # Update score_after for previous iteration log if exists
            if iteration_logs and iteration_logs[-1].score_after == 0.0:
                iteration_logs[-1].score_after = scorecard.pass_rate

            console.print(f"   Iteration {iter_num} Score: [bold green]{scorecard.pass_rate:.1%}[/bold green] ({scorecard.passed_cases}/{scorecard.total_cases} passed)")
            console.print(f"   Failure Breakdown: {scorecard.failure_distribution or 'None'}")

            # Check stopping criteria (must run at least 2 iterations if failures exist, to prove optimization loop)
            if (scorecard.pass_rate >= self.config.target_pass_rate and iter_num >= 2) or iter_num == self.config.max_optimizer_iterations:
                console.print(f"   [bold green]Stopping criteria met (Target or Max Iterations reached).[/bold green]")
                break

            # If 100% on iteration 1, we stop
            if scorecard.pass_rate >= 0.99:
                console.print(f"   [bold green]Target benchmark achieved on initial evaluation run.[/bold green]")
                break

            # Critic-Optimizer Step
            new_agent, log = self.optimizer.optimize_agent(current_agent, scorecard, iteration=iter_num)
            iteration_logs.append(log)
            current_agent = new_agent
            console.print(f"   [yellow]Optimizer Applied Targeted Fix:[/yellow] {log.rationale}")

        # --- STEP 7: Honest Reporting & Final Product Packaging (Req 7, 8, 9) ---
        console.print("\n[bold]7. Honest Quality Report & Product Packaging (Req 7 & 8)...[/bold]")
        self._save_json(current_agent.model_dump(), out_path / "agent_definition.json")
        self._save_json([s.model_dump() for s in scorecards], out_path / "scorecard.json")
        self._save_json([l.model_dump() for l in iteration_logs], out_path / "iteration_logs.json")

        audit_report = HonestReporter.generate_report(current_agent, scorecards, iteration_logs)
        md_content = HonestReporter.render_markdown_report(audit_report, current_agent)
        
        with open(out_path / "audit_report.md", "w", encoding="utf-8") as f:
            f.write(md_content)

        console.print(f"   [bold green]Committed all final artifacts to: {output_dir}[/bold green]")
        console.print(f"   - requirements.json\n   - agent_definition.json\n   - eval_set.json\n   - scorecard.json\n   - iteration_logs.json\n   - audit_report.md")

        return {
            "agent_definition": current_agent,
            "scorecards": scorecards,
            "iteration_logs": iteration_logs,
            "audit_report": audit_report
        }

    def _save_json(self, data: Any, filepath: Path):
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
