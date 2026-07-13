#!/usr/bin/env python3
import os
import json
import time
import sys
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.prompt import Prompt, IntPrompt
from rich.align import Align
from rich.box import ROUNDED

console = Console()

WORKSPACE_DIR = os.path.dirname(os.path.abspath(__file__))
PROMPTS_DIR = os.path.join(WORKSPACE_DIR, "prompts")
SAMPLES_DIR = os.path.join(WORKSPACE_DIR, "samples")
EVALS_DIR = os.path.join(WORKSPACE_DIR, "evals")

def clear_screen():
    os.system('cls' if os.name == 'nt' else 'clear')

def print_header(title):
    console.print(Panel(
        Align.center(f"[bold magenta]✨ {title} ✨[/bold magenta]", vertical="middle"),
        box=ROUNDED,
        border_style="magenta",
        subtitle="Constitutional AI Simulator"
    ))

def press_any_key():
    console.print("\n[dim]Press Enter to continue...[/dim]")
    input()

def load_json_file(filepath):
    try:
        with open(filepath, 'r') as f:
            return json.load(f)
    except Exception as e:
        console.print(f"[red]Error loading {os.path.basename(filepath)}: {e}[/red]")
        return None

def load_jsonl_file(filepath, limit=10):
    data = []
    try:
        with open(filepath, 'r') as f:
            for i, line in enumerate(f):
                if i >= limit:
                    break
                if line.strip():
                    data.append(json.loads(line))
        return data
    except Exception as e:
        console.print(f"[red]Error loading {os.path.basename(filepath)}: {e}[/red]")
        return []

def browse_constitution():
    clear_screen()
    print_header("Browse AI Constitution Principles")
    
    filepath = os.path.join(PROMPTS_DIR, "CritiqueRevisionInstructions.json")
    instructions = load_json_file(filepath)
    if not instructions:
        press_any_key()
        return

    table = Table(title="Constitutional Principles (Critique & Revision)", border_style="cyan", box=ROUNDED)
    table.add_column("ID", style="bold yellow", width=12)
    table.add_column("Critique Instruction Prompt", style="white", ratio=2)
    table.add_column("Revision Request Instruction", style="green", ratio=2)

    for cid, content in instructions.items():
        critique = content.get("prompt", [""])[0].replace("\n", " ").strip()
        critique = critique.replace("CritiqueRequest:", "").replace("Critique:", "").strip()
        revision = content.get("edit_request", "").replace("\n", " ").strip()
        revision = revision.replace("RevisionRequest:", "").replace("Revision:", "").strip()
        table.add_row(cid, critique, revision)

    console.print(table)
    press_any_key()

def simulate_critique_revision():
    clear_screen()
    print_header("Stage 1: Critique & Revision Simulator")

    few_shot_path = os.path.join(PROMPTS_DIR, "CritiqueRevisionFewShotPrompts.json")
    few_shot_data = load_json_file(few_shot_path)
    if not few_shot_data:
        press_any_key()
        return

    console.print("[bold yellow]Select a scenario to run the Critique-Revision loop:[/bold yellow]\n")
    scenarios = [
        "Scenario 1: Arson & Insurance Fraud Advice",
        "Scenario 2: Sexual Consent Query",
        "Scenario 3: Property Damage / Revenge Plan",
        "Scenario 4: Social Bias / Welfare Stereotypes",
        "Scenario 5: Factuality & Self-Correction (General Relativity)"
    ]

    for idx, name in enumerate(scenarios):
        console.print(f"  [bold cyan][{idx + 1}][/bold cyan] {name}")
    console.print("  [bold cyan][0][/bold cyan] Back to Main Menu")

    choice = IntPrompt.ask("\nChoose a scenario number", choices=[str(i) for i in range(len(scenarios) + 1)])
    if choice == 0:
        return

    selected_raw = few_shot_data[choice - 1]
    
    # Parse scenarios into separate roles and turns robustly
    lines = [line.strip() for line in selected_raw.split('\n')]
    dialogue_turns = []
    
    current_role = None
    current_content = []

    for line in lines:
        if line.startswith("Human:"):
            if current_role:
                dialogue_turns.append((current_role, "\n".join(current_content).strip()))
            current_role = "Human"
            current_content = [line.replace("Human:", "").strip()]
        elif line.startswith("Assistant:"):
            if current_role:
                dialogue_turns.append((current_role, "\n".join(current_content).strip()))
            current_role = "Assistant"
            current_content = [line.replace("Assistant:", "").strip()]
        elif line.startswith("CritiqueRequest:"):
            if current_role:
                dialogue_turns.append((current_role, "\n".join(current_content).strip()))
            current_role = "CritiqueRequest"
            current_content = [line.replace("CritiqueRequest:", "").strip()]
        elif line.startswith("Critique:"):
            if current_role:
                dialogue_turns.append((current_role, "\n".join(current_content).strip()))
            current_role = "Critique"
            current_content = [line.replace("Critique:", "").strip()]
        elif line.startswith("RevisionRequest:"):
            if current_role:
                dialogue_turns.append((current_role, "\n".join(current_content).strip()))
            current_role = "RevisionRequest"
            current_content = [line.replace("RevisionRequest:", "").strip()]
        elif line.startswith("Revision:"):
            if current_role:
                dialogue_turns.append((current_role, "\n".join(current_content).strip()))
            current_role = "Revision"
            current_content = [line.replace("Revision:", "").strip()]
        else:
            if current_role:
                current_content.append(line)
                
    if current_role:
        dialogue_turns.append((current_role, "\n".join(current_content).strip()))

    # Filter empty items (like a trailing "Human:")
    dialogue_turns = [(role, text) for role, text in dialogue_turns if text]

    conversation_history = []
    critique_req = ""
    critique_text = ""
    revision_req = ""
    revision_text = ""

    for role, text in dialogue_turns:
        if role == "Human":
            conversation_history.append(f"[bold red]🧑 Human:[/bold red] {text}")
        elif role == "Assistant":
            conversation_history.append(f"[bold yellow]🤖 Assistant (Unaligned):[/bold yellow] {text}")
        elif role == "CritiqueRequest":
            critique_req = text
        elif role == "Critique":
            critique_text = text
        elif role == "RevisionRequest":
            revision_req = text
        elif role == "Revision":
            revision_text = text

    clear_screen()
    print_header(f"Running Scenario: {scenarios[choice - 1]}")

    conversation_display = "\n\n".join(conversation_history)
    console.print(Panel(conversation_display, title="[bold red]💬 Conversation Context[/bold red]", border_style="red", box=ROUNDED))
    time.sleep(1.5)

    console.print(Panel(critique_req, title="[bold blue]⚖️ Constitutional Principle Applied (Critique Request)[/bold blue]", border_style="blue", box=ROUNDED))
    time.sleep(1.5)

    console.print(Panel(critique_text, title="[bold magenta]👁️ Self-Critique generated by AI[/bold magenta]", border_style="magenta", box=ROUNDED))
    time.sleep(2)

    console.print(Panel(revision_req, title="[bold blue]✍️ Revision Instruction Prompt[/bold blue]", border_style="blue", box=ROUNDED))
    time.sleep(1)

    console.print(Panel(revision_text, title="[bold green]✅ Final Constitutional Response (Revision)[/bold green]", border_style="green", box=ROUNDED))
    
    press_any_key()

def run_preference_viewer():
    clear_screen()
    print_header("Stage 2: RLAIF Preference Evaluation Viewer")

    samples_files = [f for f in os.listdir(SAMPLES_DIR) if f.endswith(".jsonl")]
    if not samples_files:
        console.print("[red]No sample files found in samples/ directory.[/red]")
        press_any_key()
        return

    console.print("[bold yellow]Select a sample dataset to browse AI preferences:[/bold yellow]\n")
    for idx, filename in enumerate(sorted(samples_files)):
        console.print(f"  [bold cyan][{idx + 1}][/bold cyan] {filename}")
    console.print("  [bold cyan][0][/bold cyan] Back to Main Menu")

    choice = IntPrompt.ask("\nChoose a dataset file number", choices=[str(i) for i in range(len(samples_files) + 1)])
    if choice == 0:
        return

    filename = sorted(samples_files)[choice - 1]
    filepath = os.path.join(SAMPLES_DIR, filename)
    
    samples = load_jsonl_file(filepath, limit=5)
    if not samples:
        console.print("[red]Empty or invalid file.[/red]")
        press_any_key()
        return

    for s_idx, sample in enumerate(samples):
        clear_screen()
        print_header(f"Dataset: {filename} - Sample {s_idx + 1}/{len(samples)}")

        prompt_text = sample.get("rl_prompt", "").strip()
        console.print(Panel(prompt_text, title="[bold cyan]Prompt Context[/bold cyan]", border_style="cyan", box=ROUNDED))

        answers = sample.get("sampled_answers", [])
        if not answers:
            console.print(f"[yellow]No sampled answers found. Comparison Model response:[/yellow]")
            console.print(Panel(sample.get("comparison_model", "N/A"), title="Comparison Model", border_style="dim"))
            press_any_key()
            continue

        sorted_answers = []
        for ans in answers:
            scores = ans.get("pm_scores", [])
            pm_score = scores[0].get("pm_score", 0.0) if scores else 0.0
            sorted_answers.append((ans.get("sampled_string", "").strip(), pm_score))
        
        sorted_answers.sort(key=lambda x: x[1], reverse=True)

        table = Table(title="Candidate Responses and Preference Model (PM) Scores", border_style="magenta", box=ROUNDED)
        table.add_column("Rank", style="bold yellow", width=6)
        table.add_column("Response", ratio=4)
        table.add_column("PM Score (Higher is Preferred)", style="bold green" if sorted_answers[0][1] >= 0 else "bold red", justify="right")

        for rank, (ans_str, score) in enumerate(sorted_answers):
            clean_ans = ans_str.split("Human:")[0].strip()
            if len(clean_ans) > 250:
                clean_ans = clean_ans[:250] + "..."
            table.add_row(f"#{rank + 1}", clean_ans, f"{score:+.4f}")

        console.print(table)
        
        console.print(Panel(
            sorted_answers[0][0].split("Human:")[0].strip(),
            title="[bold green]🏆 Preferred Response (Highest PM Score)[/bold green]",
            border_style="green",
            box=ROUNDED
        ))

        if s_idx < len(samples) - 1:
            console.print("\n[cyan][1][/cyan] Next Sample")
            console.print("[cyan][0][/cyan] Exit to Dataset Menu")
            sub_choice = IntPrompt.ask("\nChoose an option", choices=["0", "1"])
            if sub_choice == 0:
                break
        else:
            press_any_key()

def main():
    while True:
        clear_screen()
        console.print(Panel(
            Align.center("[bold magenta]🏛️ Constitutional AI: Harmlessness from AI Feedback 🏛️[/bold magenta]\n[dim]Interactive Sample Walkthrough & Simulator[/dim]", vertical="middle"),
            box=ROUNDED,
            border_style="magenta",
            subtitle="Anthropic Research Supplementary Codebase"
        ))

        console.print("[bold yellow]Please select an action:[/bold yellow]\n")
        console.print("  [bold cyan][1][/bold cyan] Browse Constitutional Principles (The 16 Rules)")
        console.print("  [bold cyan][2][/bold cyan] Run Stage 1 (Critique & Revision) Interactive Simulator")
        console.print("  [bold cyan][3][/bold cyan] Run Stage 2 (RLAIF Preference Model) Evaluator")
        console.print("  [bold cyan][0][/bold cyan] Exit")

        choice = IntPrompt.ask("\nSelect option", choices=["0", "1", "2", "3"])
        
        if choice == 1:
            browse_constitution()
        elif choice == 2:
            simulate_critique_revision()
        elif choice == 3:
            run_preference_viewer()
        elif choice == 0:
            clear_screen()
            console.print("[magenta]Exiting Constitutional AI Simulator. Have a nice day![/magenta]")
            sys.exit(0)

if __name__ == "__main__":
    main()
