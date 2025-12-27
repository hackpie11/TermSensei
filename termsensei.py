#!/usr/bin/env python3
"""
TermSensei - The Hacker's CLI Companion
Parses Linux commands, explains them, and checks for safety.
"""

import sys
import shlex
import argparse
import re

# Try importing rich, provide a fallback message if missing
try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    from rich.style import Style
    from rich import box
    from rich.markdown import Markdown
except ImportError:
    print("❌ Error: 'rich' library is required for the hacker aesthetic.")
    print("   Run: pip install -r requirements.txt")
    sys.exit(1)

console = Console()

# --- Knowledge Base ---

COMMAND_DB = {
    "ls": "List directory contents",
    "cd": "Change the shell working directory",
    "grep": "Print lines that match patterns",
    "rm": "Remove files or directories",
    "cp": "Copy files and directories",
    "mv": "Move (rename) files",
    "chmod": "Change file mode bits",
    "chown": "Change file owner and group",
    "sudo": "Execute a command as another user (usually root)",
    "cat": "Concatenate files and print on the standard output",
    "echo": "Display a line of text",
    "curl": "Transfer data from or to a server",
    "wget": "The non-interactive network downloader",
    "tar": "An archiving utility",
    "git": "The stupid content tracker (Version Control)",
    "docker": "A self-sufficient runtime for containers",
    "ssh": "OpenSSH SSH client (remote login program)",
    "dd": "Convert and copy a file (Data Duplicator/Disk Destroyer)",
    "kill": "Send a signal to a process",
    "ps": "Report a snapshot of the current processes",
    "top": "Display Linux processes",
    "htop": "Interactive process viewer",
    "df": "Report file system disk space usage",
    "du": "Estimate file space usage",
    "mkdir": "Make directories",
    "touch": "Change file timestamps (or create empty file)",
    "useradd": "Create a new user or update default new user information",
    "usermod": "Modify a user account",
    "passwd": "Change user password",
    "ping": "Send ICMP ECHO_REQUEST to network hosts",
    ":(){ :|:& };:": "Fork Bomb (Bash function)",
}

FLAG_DB = {
    "-r": "Recursive (operate on directories)",
    "-R": "Recursive (operate on directories)",
    "-f": "Force (ignore nonexistent files and arguments, never prompt)",
    "-i": "Interactive (prompt before every removal/overwrite)",
    "-l": "Long format (show permissions, owner, size, etc.)",
    "-a": "All (do not ignore entries starting with .)",
    "-h": "Human-readable (print sizes like 1K 234M 2G)",
    "-v": "Verbose (explain what is being done)",
    "-p": "Parents (no error if existing, make parent directories as needed)",
    "-z": "Filter the archive through gzip",
    "-x": "Extract files from an archive",
    "-c": "Create a new archive",
    "-9": "Kill signal (SIGKILL - Force Kill)",
}

# --- Safety Logic ---

class SafetyReport:
    def __init__(self, risk_level, warnings, suggestions):
        self.risk_level = risk_level  # "SAFE", "CAUTION", "DANGEROUS", "CRITICAL"
        self.warnings = warnings
        self.suggestions = suggestions

def analyze_safety(parts):
    warnings = []
    suggestions = []
    risk = "SAFE"

    if not parts:
        return SafetyReport("SAFE", [], [])

    cmd = parts[0]
    args = parts[1:]
    arg_str = " ".join(args)

    # 1. rm checks
    if cmd == "rm":
        if "/" in args and ("-rf" in args or ("-r" in args and "-f" in args)):
             # Crude check for root nuke
            risk = "CRITICAL"
            warnings.append("☢️  POTENTIAL ROOT NUKE DETECTED. 'rm -rf /' will destroy the system.")
            suggestions.append("Do not run this unless you are inside a VM you want to destroy.")
        elif "-rf" in arg_str or ("-r" in args and "-f" in args):
            risk = "DANGEROUS"
            warnings.append("⚠️  'Force Recursive' delete is permanent and silent.")
            suggestions.append("Use '-i' (interactive) instead of '-f' to verify deletions.")
            suggestions.append("Consider using 'trash-cli' to move files to trash instead of permanent deletion.")

    # 2. chmod checks
    elif cmd == "chmod":
        if "777" in args or "-R 777" in arg_str:
            risk = "DANGEROUS"
            warnings.append("⚠️  Permissions 777 give read/write/execute access to EVERYONE.")
            suggestions.append("Use '755' (rwxr-xr-x) for directories or '644' (rw-r--r--) for files.")

    # 3. dd checks
    elif cmd == "dd":
        risk = "CAUTION"
        warnings.append("⚠️  'dd' can overwrite disks if 'of=' (output file) points to a device.")
        suggestions.append("Triple-check the 'of=/dev/...' target.")
        suggestions.append("Use 'status=progress' to see what's happening.")

    # 4. Fork bomb
    elif ":(){" in cmd or "fork" in arg_str.lower():
        if ":|:&" in arg_str or ":|:&" in cmd:
            risk = "CRITICAL"
            warnings.append("☢️  FORK BOMB DETECTED. This will crash your system by exhausting resources.")
            suggestions.append("DO NOT EXECUTE.")

    # 5. Piping curl to bash
    if "curl" in parts and "|" in parts and "bash" in parts:
        risk = "DANGEROUS"
        warnings.append("⚠️  Piping unknown internet scripts directly into bash is risky.")
        suggestions.append("Download the script first, inspect it, then run it.")

    # 6. Sudo generic
    if cmd == "sudo" and len(parts) > 1:
        # Recursive analysis for sudo
        sub_report = analyze_safety(parts[1:])
        if sub_report.risk_level in ["DANGEROUS", "CRITICAL"]:
            risk = sub_report.risk_level
            warnings.extend(sub_report.warnings)
            suggestions.extend(sub_report.suggestions)
            warnings.append("🔒 Running dangerous commands as root (sudo) amplifies the risk.")

    return SafetyReport(risk, warnings, suggestions)

# --- UI Rendering ---

def print_banner():
    banner = """
  _______                  _____                      _ 
 |__   __|                / ____|                    (_)
    | | ___ __ _ __ ___ | (___   ___ _ __  ___  ___ _ 
    | |/ _ \ '__| '_ ` _ \ \___ \ / _ \ '_ \/ __|/ _ \ |
    | |  __/ |  | | | | | |____) |  __/ | | \__ \  __/ |
    |_|\___|_|  |_| |_| |_|_____/ \___|_| |_|___/\___|_|
                                                        
    """
    console.print(Text(banner, style="bold green"))
    console.print(Panel("COMBAT READY // CLI ANALYZER v1.0", style="bold green on black", expand=False))
    console.print()

def explain_command(command_str):
    try:
        parts = shlex.split(command_str)
    except ValueError as e:
        console.print(f"[bold red]❌ Parse Error:[/bold red] {e}")
        return

    if not parts:
        return

    # Create Analysis Table
    table = Table(title="Command Deconstruction", show_header=True, header_style="bold magenta", box=box.ROUNDED)
    table.add_column("Type", style="cyan", width=12)
    table.add_column("Part", style="yellow")
    table.add_column("Description", style="white")

    for i, part in enumerate(parts):
        description = "Unknown argument/path"
        part_type = "Argument"

        if i == 0:
            part_type = "Command"
            description = COMMAND_DB.get(part, "External Command / Binary")
        elif part.startswith("-"):
            part_type = "Flag/Option"
            # Strip dashed to match DB keys loosely if needed, currently exact match
            description = FLAG_DB.get(part, "Modifier flag")
        elif "|" in part:
            part_type = "Operator"
            description = "Pipe (Output to next command)"
        elif ">" in part or ">>" in part:
             part_type = "Operator"
             description = "Redirection (Write to file)"
        
        table.add_row(part_type, part, description)

    console.print(table)

    # Safety Check
    report = analyze_safety(parts)
    
    # Render Safety Panel
    risk_color = {
        "SAFE": "green",
        "CAUTION": "yellow",
        "DANGEROUS": "red",
        "CRITICAL": "bold white on red blink"
    }.get(report.risk_level, "white")

    risk_icon = {
        "SAFE": "🛡️",
        "CAUTION": "⚠️",
        "DANGEROUS": "💀",
        "CRITICAL": "☢️"
    }.get(report.risk_level, "")

    # Warnings
    warning_text = ""
    for w in report.warnings:
        warning_text += f"\n{w}"
    
    # Suggestions
    suggestion_text = ""
    for s in report.suggestions:
        suggestion_text += f"\n💡 {s}"

    content = f"[bold]Risk Level:[/bold] [{risk_color}]{risk_icon} {report.risk_level}[/{risk_color}]\n"
    
    if warning_text:
        content += f"\n[bold yellow]Warnings:[/bold yellow]{warning_text}\n"
    
    if suggestion_text:
        content += f"\n[bold cyan]Tactical Advice:[/bold cyan]{suggestion_text}"

    if report.risk_level == "SAFE":
        content += "\n[italic green]System Green. No obvious threats detected.[/italic green]"

    console.print(Panel(content, title="Tactical Analysis", border_style=risk_color, expand=False))


def main():
    print_banner()

    parser = argparse.ArgumentParser(description="TermSensei - CLI Command Analyzer")
    parser.add_argument("command", nargs="*", help="The command to analyze")
    args = parser.parse_args()

    if args.command:
        # Direct mode
        cmd_str = " ".join(args.command)
        console.print(f"[bold]Target:[/bold] [on black]{cmd_str}[/on black]\n")
        explain_command(cmd_str)
    else:
        # Interactive mode
        console.print("[dim]Enter a Linux command to analyze (Ctrl+C to exit)[/dim]")
        while True:
            try:
                cmd_str = console.input("\n[bold green]➜[/bold green] ")
                if not cmd_str.strip():
                    continue
                explain_command(cmd_str)
            except (KeyboardInterrupt, EOFError):
                console.print("\n[bold red]System Offline.[/bold red]")
                break

if __name__ == "__main__":
    main()
