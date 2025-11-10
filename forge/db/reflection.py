from dataclasses import dataclass, field
from typing import List, Optional
from sqlalchemy import create_engine, inspect
from sqlalchemy.exc import NoSuchModuleError

@dataclass
class ColumnSpec:
    name: str
    type: str
    nullable: bool
    primary_key: bool
    unique: bool
    default: Optional[str] = None

@dataclass
class ForeignKeySpec:
    column: str
    refers_to_table: str
    refers_to_column: str

@dataclass
class ModelSpec:
    table: str
    schema: str
    class_name: str
    snake_name: str
    columns: List[ColumnSpec] = field(default_factory=list)
    foreign_keys: List[ForeignKeySpec] = field(default_factory=list)

@dataclass
class MetaSpec:
    models: List[ModelSpec]


def _normalize_dsn(dsn: str) -> str:
    """
    Rend le DSN compatible SQLAlchemy.
    - postgres://  -> postgresql+psycopg://
    - postgresql:// -> postgresql+psycopg:// (si driver non précisé)
    """
    d = dsn.strip()
    if d.startswith("postgres://"):
        return "postgresql+psycopg://" + d[len("postgres://"):]
    if d.startswith("postgresql://") and "+psycopg" not in d and "+psycopg2" not in d and "+pg8000" not in d:
        return d.replace("postgresql://", "postgresql+psycopg://", 1)
    return d


def reflect_metadata(dsn: str, include: str = "*", exclude: str = "") -> MetaSpec:
    dsn = _normalize_dsn(dsn)
    try:
        engine = create_engine(dsn)
    except NoSuchModuleError as e:
        raise RuntimeError(
            "Impossible de charger le dialecte/driver pour ce DSN. "
            "Essayez par ex. 'postgresql+psycopg://user:pass@host:5432/db' "
            "et vérifiez que 'psycopg[binary]' est installé."
        ) from e

    insp = inspect(engine)

    import fnmatch
    include_patterns = [p.strip() for p in include.split(',') if p.strip()]
    exclude_patterns = [p.strip() for p in exclude.split(',') if p.strip()]

    def allowed(schema_table: str) -> bool:
        ok = any(fnmatch.fnmatch(schema_table, pat) for pat in include_patterns) if include_patterns else True
        bad = any(fnmatch.fnmatch(schema_table, pat) for pat in exclude_patterns)
        return ok and not bad

    models: List[ModelSpec] = []
    for schema in insp.get_schema_names():
        for table in insp.get_table_names(schema=schema):
            st = f"{schema}.{table}"
            if not allowed(st):
                continue
            cols = []
            uniques = {u['name'] for u in insp.get_unique_constraints(table, schema=schema) if u.get('name')}
            pk_cols = set(insp.get_pk_constraint(table, schema=schema).get('constrained_columns') or [])
            for c in insp.get_columns(table, schema=schema):
                cols.append(ColumnSpec(
                    name=c['name'],
                    type=str(c['type']),
                    nullable=c.get('nullable', True),
                    primary_key=c['name'] in pk_cols,
                    unique=False,
                    default=str(c.get('default')) if c.get('default') else None,
                ))
            fks = []
            for fk in insp.get_foreign_keys(table, schema=schema):
                rt = fk['referred_table']
                rs = fk.get('referred_schema') or schema
                lc = fk['constrained_columns'][0]
                rc = fk['referred_columns'][0]
                fks.append(ForeignKeySpec(column=lc, refers_to_table=f"{rs}.{rt}", refers_to_column=rc))
            class_name = ''.join(p.title() for p in table.split('_'))
            snake_name = table.lower()
            models.append(ModelSpec(table=table, schema=schema, class_name=class_name, snake_name=snake_name, columns=cols, foreign_keys=fks))
    return MetaSpec(models=models)
