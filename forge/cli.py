import json
import os
import pathlib
import click
from forge.db.reflection import reflect_metadata
from forge.scaffolder.renderer import render_templates
from forge.scaffolder.writers import write_scaffold
from forge.postman.exporters import build_postman

@click.group()
def cli():
    """Flask Forge CLI"""

@cli.command()
@click.argument("out", type=click.Path())
def quickstart(out):
    """Crée un squelette d’API minimal (extensions, auth, permissions)."""
    pathlib.Path(out).mkdir(parents=True, exist_ok=True)
    context = {
        "project_name": pathlib.Path(out).name,
    }
    # ⬇️ on exclut les templates de blueprints (ils nécessitent 'model')
    files = render_templates("app", context, exclude_globs=["app/blueprints/**"])
    write_scaffold(out, files)
    click.echo(f"✔ Squelette créé dans {out}")

@cli.command()
@click.option("--dsn", required=True, help="Ex: postgresql+psycopg://user:pass@host:5432/db (postgres:// sera corrigé)")
@click.option("--out", required=True, type=click.Path(), help="Dossier du projet API (quickstart)")
@click.option("--include", default="*", help="Filtre tables (glob), ex: public.user*,public.order*")
@click.option("--exclude", default="", help="Exclure tables (glob)")
def generate(dsn, out, include, exclude):
    """Génère CRUD pour toutes les tables du DSN fourni."""
    md = reflect_metadata(dsn, include=include, exclude=exclude)
    ctx = {
        "models": md.models,   # liste d’objets ModelSpec (voir reflection.py)
    }
    files = []
    for m in md.models:
        files += render_templates(f"app/blueprints/{{{{ model.snake_name }}}}", {"model": m})
    # Postman collection
    postman = build_postman(md)
    files.append({
        "path": "postman_collection.generated.json",
        "content": json.dumps(postman, indent=2, ensure_ascii=False)
    })
    write_scaffold(out, files)
    click.echo("✔ Génération terminée")

if __name__ == "__main__":
    cli()