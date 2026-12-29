#!/usr/bin/env python3
"""Offline, additive Codex skill installer. Requires Python 3.9+."""
import argparse
import json
import os
from pathlib import Path
import re
import shutil
import stat
import sys
import tempfile

ROOT = Path(__file__).resolve().parent
SOURCE = ROOT / "skills"
MANIFEST = ROOT / "skills.json"


def check_bundle():
    data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    modes = {}
    for group, count in (("automatic", 10), ("manual", 20)):
        if len(data[group]) != count:
            raise ValueError("Unexpected skill count in " + group)
        for name in data[group]:
            if not re.fullmatch("[a-z0-9-]+", name) or name in modes:
                raise ValueError(f"Invalid or duplicate skill: {name}")
            modes[name] = group
    if SOURCE.is_symlink() or {d.name for d in SOURCE.iterdir() if d.is_dir()} != set(modes):
        raise ValueError("Skill directories differ from skills.json")
    for name, mode in modes.items():
        folder = SOURCE / name
        if folder.is_symlink():
            raise ValueError(f"Linked skill directory: {name}")
        for f in folder.rglob("*"):
            if f.is_symlink() or not (f.is_dir() or f.is_file()):
                raise ValueError(f"Unexpected entry: {f}")
            if f.name in {".git", ".env", "node_modules", ".codex-progress", "__pycache__"}:
                raise ValueError(f"Unexpected content: {f}. Use a clean checkout.")
        if list(folder.rglob("SKILL.md")) != [folder / "SKILL.md"]:
            raise ValueError(f"Expected exactly one entry in {name}")
        text = (folder / "SKILL.md").read_text(encoding="utf-8")
        header = text.split("---\n", 2)
        if len(header) != 3 or not re.search(rf"(?m)^name:\s*{re.escape(name)}\s*$", header[1]):
            raise ValueError(f"Inconsistent skill name: {name}")
        policy = (folder / "agents/openai.yaml").read_text(encoding="utf-8")
        found = re.findall(r"(?m)^  allow_implicit_invocation: (true|false)\s*$", policy)
        if found != ["true" if mode == "automatic" else "false"]:
            raise ValueError(f"Inconsistent invocation policy: {name}")
    return modes


def discover(roots):
    seen = {}
    for root in roots:
        if not root.is_dir():
            continue
        for folder in root.iterdir():
            if folder.name.startswith("."):
                continue
            seen.setdefault(folder.name, folder)
            entry = folder / "SKILL.md"
            if not entry.is_file():
                continue
            fields = entry.read_text(encoding="utf-8-sig", errors="replace").split("---\n", 2)
            if len(fields) == 3:
                match = re.search(r"(?m)^name:[ \t]*['\"]?([a-zA-Z0-9_-]+)", fields[1])
                if match:
                    seen.setdefault(match[1], folder)
    return seen


def verify_copy(name, dest):
    for entry in (SOURCE / name).rglob("*"):
        if entry.is_file():
            target = dest / entry.relative_to(SOURCE / name)
            if not target.is_file() or target.is_symlink() or target.read_bytes() != entry.read_bytes():
                raise ValueError(f"Different or missing: {target}")


def copy_one(name, root):
    # Prepare and check a complete copy before reserving a new destination.
    with tempfile.TemporaryDirectory(dir=root, prefix=".install-") as td:
        temp = Path(td) / name
        shutil.copytree(SOURCE / name, temp)
        verify_copy(name, temp)
        for f in temp.rglob("*"):
            if f.is_file() and (f.suffix == ".sh" or f.name == "statechart"):
                f.chmod(f.stat().st_mode | stat.S_IXUSR)
        dest = root / name
        dest.mkdir()  # fail if someone else just created it
        try:
            for child in temp.iterdir():
                child.rename(dest / child.name)
            verify_copy(name, dest)
        except Exception:
            print(f"Incomplete installation, inspect before retrying: {dest}", file=sys.stderr)
            raise


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    group = ap.add_mutually_exclusive_group()
    group.add_argument("--apply", action="store_true", help="install missing skills")
    group.add_argument("--verify", action="store_true", help="check installed copies")
    ap.add_argument("--dest", type=Path, help="isolated skills directory instead of user scope")
    ap.add_argument("--only", nargs="+", metavar="NAME", help="install or verify only named skills")
    args = ap.parse_args()
    modes = check_bundle()
    names = sorted(set(args.only or modes))
    if any(n not in modes for n in names):
        ap.error("Unknown skill name. See skills.json.")
    codex = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    dest = (args.dest or codex / "skills").expanduser().resolve()
    if dest == ROOT or dest.is_relative_to(SOURCE):
        ap.error("Choose an installation directory outside the source skills")
    roots = [dest] if args.dest else [dest, Path.home()/".agents/skills"]
    existing = discover(roots)
    print("Target:", dest)
    counts = {}
    for name in names:
        path = dest / name
        if args.verify:
            try:
                if path.is_symlink():
                    raise ValueError("symlink")
                verify_copy(name, path)
                status = "verified"
            except (OSError, ValueError) as exc:
                status = "missing-or-different"
                print("  ", exc)
        elif name in existing or os.path.lexists(path):
            status = "skip-existing"
            path = existing.get(name, path)
        elif args.apply:
            dest.mkdir(mode=0o700, parents=True, exist_ok=True)
            copy_one(name, dest)
            status = "installed"
        else:
            status = "would-install"
        counts[status] = counts.get(status, 0) + 1
        print(f"{status:22} {modes[name]:10} {name}", path if status == "skip-existing" else "")
    print("  ".join(f"{k}={v}" for k, v in counts.items()))
    if not args.apply and not args.verify:
        print("Preview only. Run with --apply to install missing skills.")
    return int(bool(counts.get("missing-or-different")))


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (OSError, ValueError, KeyError) as error:
        sys.exit(f"Error: {error}")
