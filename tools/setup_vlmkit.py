"""Optional user-local CLI dependencies for vlmkit. Run only after installing the skill."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import tempfile


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest", type=Path, help="same skill directory as install.py --dest")
    parser.add_argument("--chromium", action="store_true", help="also install Playwright Chromium")
    args = parser.parse_args()
    home = Path(os.environ.get("CODEX_HOME") or Path.home() / ".codex").expanduser()
    bundle = (args.dest or home / "skills").expanduser() / "vlmkit"
    source = Path(__file__).resolve().parents[1]
    if not (bundle / "SKILL.md").is_file() or bundle.is_symlink():
        raise SystemExit("Install this collection's vlmkit first.")
    if (source / "skills/vlmkit/SKILL.md").read_bytes() != (bundle / "SKILL.md").read_bytes():
        raise SystemExit("Different vlmkit skill detected. No changes made.")
    npm, node = shutil.which("npm"), shutil.which("node")
    if not node or not npm or int(subprocess.check_output(
        [node, "-p", "process.versions.node.split('.')[0]"], text=True
    )) < 24:
        raise SystemExit("Select Node.js 24+ and npm on PATH first.")
    cli = Path("node_modules/@mizchi/vlmkit/dist/vlmkit.mjs")
    dest = bundle / "runtime"
    if dest.is_symlink():
        raise SystemExit("Unexpected linked runtime directory.")
    if not dest.exists():
        with tempfile.TemporaryDirectory(dir=bundle, prefix=".setup-") as work:
            folder = Path(work) / "runtime"
            folder.mkdir()
            for name in ("package.json", "package-lock.json"):
                shutil.copyfile(source / "tools/vlmkit" / name, folder / name)
            subprocess.run([npm, "ci", "--ignore-scripts", "--no-audit", "--no-fund"], cwd=folder, check=True)
            subprocess.run([node, str(folder / cli), "--version"], cwd=folder, check=True)
            folder.rename(dest)
    else:
        for name in ("package.json", "package-lock.json"):
            f = dest / name
            if not f.is_file() or f.read_bytes() != (source / "tools/vlmkit" / name).read_bytes():
                raise SystemExit("Different runtime detected. No changes made.")
    subprocess.run([node, str((dest / cli).resolve()), "--version"], check=True)
    if args.chromium:
        env = dict(os.environ, PLAYWRIGHT_SKIP_BROWSER_GC="1")
        subprocess.run([node, str((dest / "node_modules/playwright/cli.js").resolve()),
                        "install", "chromium"], check=True, env=env)
    print("CLI:", dest / cli)


if __name__ == "__main__":
    main()
