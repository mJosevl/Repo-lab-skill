"""Chequeo sin API: ¿existe el índice y está fuera de Git?"""
import os
from pathlib import Path

from indexacion import DIRECTORIO_DB

RAIZ_REPO = Path(__file__).resolve().parents[2]   # Repo-lab-skill/


def preflight_check(persist_directory: str = DIRECTORIO_DB,
                    gitignore_path: Path = RAIZ_REPO / ".gitignore") -> list[str]:
    problemas = []
    if not os.path.isdir(persist_directory):
        problemas.append(f"{persist_directory} no existe: ¿corriste la indexación?")
    if gitignore_path.exists():
        contenido = gitignore_path.read_text(encoding="utf-8")
        if Path(persist_directory).name not in contenido:
            problemas.append(f"{Path(persist_directory).name}/ no está en {gitignore_path}")
    else:
        problemas.append(f"no existe {gitignore_path}")
    return problemas


if __name__ == "__main__":
    problemas = preflight_check()
    if problemas:
        print("Preflight con problemas:")
        for p in problemas:
            print(" -", p)
    else:
        print("Preflight OK: el índice existe y está en .gitignore")
