from jinja2 import Environment, FileSystemLoader, StrictUndefined, TemplateNotFound
from pathlib import Path
import fnmatch

TEMPLATES_DIR = Path(__file__).resolve().parents[1] / "templates"

def _env():
    return Environment(
        loader=FileSystemLoader(str(TEMPLATES_DIR)),
        undefined=StrictUndefined,
        trim_blocks=True,
        lstrip_blocks=True,
    )

def render_templates(prefix: str, context: dict, exclude_globs: list[str] | None = None):
    """
    Rendu de tous les fichiers sous forge/templates/<prefix>.
    - Sur Windows, on convertit en POSIX (/) pour Jinja2.
    - exclude_globs: patterns glob POSIX (ex: ["app/blueprints/**"]) à ignorer.
    """
    env = _env()
    out = []
    base = TEMPLATES_DIR / prefix
    if base.is_file():
        raise ValueError("prefix doit être un dossier")

    exclude_globs = exclude_globs or []

    for path in base.rglob("*"):
        if path.is_dir():
            continue

        rel = path.relative_to(TEMPLATES_DIR)
        template_name = rel.as_posix()

        # skip si match un des excludes
        skip = any(fnmatch.fnmatch(template_name, pat) for pat in exclude_globs)
        if skip:
            continue

        try:
            content = env.get_template(template_name).render(**context)
        except TemplateNotFound as e:
            raise TemplateNotFound(f"{template_name} (résolu depuis {path})") from e

        target = template_name.replace(".j2", "")
        out.append({"path": target, "content": content})

    return out
