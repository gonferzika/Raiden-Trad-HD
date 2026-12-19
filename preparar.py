"""Instala a versão do framework usada pelo projeto em uma pasta nova."""
from pathlib import Path
import subprocess
import shutil

ROOT = Path(__file__).resolve().parent
BASE = "35aee4540e1d7bbe46c28a902c8e2cd68eb59b18"
REPO = "https://github.com/RetroPortingToolKit/snesrecomp.git"

def apply_overlay(target):
    subprocess.run(["git", "apply", str(ROOT / "runner.patch")], cwd=target, check=True)
    shutil.copytree(ROOT / "overlay/snesrecomp", target, dirs_exist_ok=True)

if __name__ == "__main__":
    target = ROOT / "snesrecomp"
    if target.exists():
        raise SystemExit("A pasta snesrecomp já existe. Use uma cópia limpa do projeto.")
    subprocess.run(["git", "clone", "--no-checkout", REPO, str(target)], check=True)
    for args in (["checkout", "--detach", BASE], ["submodule", "update", "--init", "--recursive"]):
        subprocess.run(["git", *args], cwd=target, check=True)
    apply_overlay(target)
    print("Framework preparado.")

