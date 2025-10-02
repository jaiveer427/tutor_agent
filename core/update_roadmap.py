import re
import os
from datetime import datetime

AGENT_FILE = "agent.py"
ROADMAP_FILE = "docs/roadmap.md"

def extract_commands(agent_file):
    """Extracts /commands from agent.py"""
    commands = set()
    with open(agent_file, "r") as f:
        content = f.read()
        matches = re.findall(r'query\.lower\(\)\s*==\s*"?(/[\w-]+)"?', content)
        startswith_matches = re.findall(r'query\.lower\(\)\.startswith\("(/[\w-]+)"\)', content)
        commands.update(matches)
        commands.update(startswith_matches)
    return sorted(commands)

def update_roadmap(commands):
    """Update roadmap.md with extracted commands"""
    if not os.path.exists(ROADMAP_FILE):
        print("⚠️ Roadmap file not found, creating a new one...")
        with open(ROADMAP_FILE, "w") as f:
            f.write("# 🚀 Hybrid Tutor Agent - Roadmap\n\n")

    with open(ROADMAP_FILE, "r") as f:
        old_content = f.read()

    # Create command table
    command_list = "\n".join([f"- `{cmd}`" for cmd in commands])

    new_section = f"""
---

## ✅ Implemented Commands (Auto-Updated)

{command_list}

_Last synced: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_
"""

    # Remove old section if exists
    if "## ✅ Implemented Commands (Auto-Updated)" in old_content:
        old_content = old_content.split("## ✅ Implemented Commands (Auto-Updated)")[0]

    # Append new section
    new_content = old_content.strip() + "\n" + new_section

    with open(ROADMAP_FILE, "w") as f:
        f.write(new_content)

    print("✅ Roadmap updated with current commands.")

if __name__ == "__main__":
    cmds = extract_commands(AGENT_FILE)
    update_roadmap(cmds)
