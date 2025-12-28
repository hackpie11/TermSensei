# TermSensei By KUSH 🥋

**The Hacker's CLI Companion.**

TermSensei is a Python-based terminal tool that analyzes Linux commands, explains what they do part-by-part, detects potential security risks, and suggests safer alternatives. It features a "cool hacker" aesthetic with rich text formatting.

![Hacker Style](https://img.shields.io/badge/Style-Hacker-green)
![Python](https://img.shields.io/badge/Python-3.x-blue)

## Features

- **Command Deconstruction:** Breaks down complex commands into binaries, flags, and arguments.
- **Explain Like I'm 5:** Provides descriptions for common Linux commands and flags.
- **Threat Detection:** Warns you about dangerous commands like `rm -rf /`, `chmod 777`, or Fork Bombs.
- **Tactical Advice:** Suggests safer alternatives (e.g., using `-i` for interactive deletion).
- **Rich UI:** Beautiful tables, panels, and colors using the `rich` library.

## Installation

1.  **Clone the directory:**
    (You already have it if you are reading this)

2.  **Set up a Virtual Environment (Recommended):**
    Modern Linux systems prevent installing packages globally to avoid conflicts.
    ```bash
    # Create the virtual environment
    python3 -m venv venv

    # Activate it (do this every time you work on the project)
    source venv/bin/activate
    ```

3.  **Install Dependencies:**
    ```bash
    pip install -r requirements.txt
    ```

4.  **Make Executable (Optional):**
    ```bash
    chmod +x termsensei.py
    ```

## Usage

### Interactive Mode
Ensure your virtual environment is active, then run:

```bash
python3 termsensei.py
```

You will see:
```text
➜ 
```
Type any command, e.g., `rm -rf /tmp/test` and hit Enter.

### Direct Mode
Pass the command you want to check as an argument.

```bash
python3 termsensei.py "chmod 777 secret.key"
```

## Example Output

**Input:** `rm -rf /`

**Output:**
- **Risk Level:** CRITICAL ☢️
- **Warning:** POTENTIAL ROOT NUKE DETECTED.
- **Advice:** Do not run this unless you are inside a VM you want to destroy.

## Customization
You can add more commands to the `COMMAND_DB` dictionary in `termsensei.py` to expand its knowledge base.
