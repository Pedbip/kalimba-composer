"""Prepare a local environment and optionally register the skill for a project or user."""

import argparse
import hashlib
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "skills" / "kalimba-composer"
ENV = ROOT / ".venv-kalimba"
PYTHON = ENV / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


# Only a known stock tree is eligible for an in-place upgrade.
V5_DIGEST = "c3de3e0ee10466f8d6eb8796c16d33ad09a4bf3187a783fbb7c54d50a2f77fd4"
V600_DIGEST = "dd1e2b0b30e7717cb2a0236dabd3bf61f0d91997d769480014272f92744d5611"


def stock_release(path, files):
    value = hashlib.sha256()
    for f in sorted(files, key=lambda p: p.as_posix()):
        data = (path / f).read_bytes().replace(b"\r\n", b"\n")
        value.update(f.as_posix().encode() + b"\0" + hashlib.sha256(data).digest())
    return value.hexdigest() in {V5_DIGEST, V600_DIGEST}


def register(agent, user):
    if agent == "codex":
        base = (
            Path(os.environ.get("CODEX_HOME", Path.home() / ".codex"))
            if user
            else ROOT / ".agents"
        )
    else:
        base = Path.home() / ".claude" if user else ROOT / ".claude"
    dest = base / "skills" / SOURCE.name
    if dest.exists():

        def files(path):
            return {
                p.relative_to(path)
                for p in path.rglob("*")
                if p.is_file() and "__pycache__" not in p.parts
            }

        expected = files(SOURCE)
        if stock_release(dest, files(dest)) and not any(
            p.is_symlink() for p in [dest, *dest.rglob("*")]
        ):
            obsolete = files(dest) - expected
            shutil.copytree(
                SOURCE,
                dest,
                dirs_exist_ok=True,
                ignore=shutil.ignore_patterns("__pycache__", "*.pyc"),
            )
            # The complete pre-upgrade tree matched a known, unmodified release.
            for relative in obsolete:
                (dest / relative).unlink()
            print("Updated stock installation at", dest)
            return
        if files(dest) != expected or not all(
            (SOURCE / p).read_bytes().replace(b"\r\n", b"\n")
            == (dest / p).read_bytes().replace(b"\r\n", b"\n")
            for p in expected
        ):
            raise SystemExit(
                f"An existing skill at {dest} differs from this copy. Your files are unchanged. "
                "Review the changes and move the existing copy before reinstalling."
            )
        print("Skill already registered at", dest)
        return
    shutil.copytree(SOURCE, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    print("Skill registered at", dest)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent", choices=["codex", "claude", "both"])
    parser.add_argument(
        "--user",
        action="store_true",
        help="Install the skill for all projects under the current user account",
    )
    parser.add_argument(
        "--test",
        action="store_true",
        help="Run the skill checks and render the trio",
    )
    args = parser.parse_args()
    if args.user and not args.agent:
        parser.error("--user requires --agent")
    if sys.version_info < (3, 10):  # noqa: UP036 - explain the minimum before installing
        parser.error("Use Python 3.10 or newer.")
    if not PYTHON.exists():
        venv.EnvBuilder(with_pip=True).create(ENV)
    deps = ["-r", str(SOURCE / "scripts" / "requirements.txt")]
    subprocess.run([str(PYTHON), "-m", "pip", "install", *deps], check=True)
    if args.test:
        base = ROOT / "output" / "test"
        subprocess.run(
            [str(PYTHON), "-B", str(SOURCE / "scripts" / "verify.py"), str(base)],
            check=True,
        )
        subprocess.run(
            [
                str(PYTHON),
                "-B",
                str(SOURCE / "scripts" / "kalimba.py"),
                "--score",
                str(SOURCE / "assets" / "trio.json"),
                "--out",
                str(base / "trio"),
                "--mp3",
                "--stems",
            ],
            check=True,
        )
    if args.agent:
        for agent in ["codex", "claude"] if args.agent == "both" else [args.agent]:
            register(agent, args.user)
    print(
        "Ready. To hear the voices, run python compose.py --demo --out output/trio --mp3"
    )


if __name__ == "__main__":
    main()
