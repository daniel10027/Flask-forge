"""
Exports utilitaires (placeholder).
Aujourd'hui: la collection Postman est générée via forge.postman.exporters.
Demain: on pourra ajouter un export OpenAPI statique, ou un SDK client.
"""
from pathlib import Path

def write_text(path: str | Path, content: str) -> None:
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text(content, encoding="utf-8")
