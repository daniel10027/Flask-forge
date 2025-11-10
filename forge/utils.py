import pkgutil
import importlib
from pathlib import Path

def snake_to_title(name: str) -> str:
    return "".join(p.capitalize() for p in name.split("_"))

def auto_register_blueprints(app, base_pkg="app.blueprints"):
    """
    Détecte et enregistre tous les blueprints générés sous app/blueprints/*/routes.py
    Chaque module doit exposer une variable `bp`.
    """
    try:
        pkg = importlib.import_module(base_pkg)
    except ModuleNotFoundError:
        return

    package_path = Path(pkg.__file__).parent
    for finder, modname, ispkg in pkgutil.iter_modules([str(package_path)]):
        # chercher app.blueprints.<modname>.routes
        routes_mod = f"{base_pkg}.{modname}.routes"
        try:
            m = importlib.import_module(routes_mod)
            bp = getattr(m, "bp", None)
            if bp is not None:
                app.register_blueprint(bp, url_prefix=f"/{modname}")
        except ModuleNotFoundError:
            continue
