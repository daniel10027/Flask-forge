"""
Mapping minimal de types DB -> SQLAlchemy (utilisable si vous raffinez le modèle généré).
Les templates actuels simplifient à Integer/String/Text ; ce module laisse la porte ouverte
à une détection plus fine si vous décidez de l'utiliser dans vos templates.
"""

def guess_sqla_column(type_str: str) -> str:
    ts = type_str.lower()
    if "int" in ts:
        return "Integer"
    if "bool" in ts:
        return "Boolean"
    if "timestamp" in ts or "datetime" in ts:
        return "DateTime"
    if "date" in ts:
        return "Date"
    if "text" in ts:
        return "Text"
    if "json" in ts:
        return "JSON"
    if "float" in ts or "real" in ts or "double" in ts or "numeric" in ts or "decimal" in ts:
        return "Float"
    # fallback
    return "String(255)"
