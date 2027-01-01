"""Launch the skill with the project interpreter without activating the environment."""

import os
import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    root = Path(__file__).resolve().parent
    python = (
        root
        / ".venv-kalimba"
        / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    )
    if not python.exists():
        python = Path(sys.executable)
    cli = root / "skills" / "kalimba-composer" / "scripts" / "kalimba.py"
    sys.exit(subprocess.call([str(python), "-B", str(cli), *sys.argv[1:]]))
