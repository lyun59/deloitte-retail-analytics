import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def test_sql_schema_checks_pass():
    spec = importlib.util.spec_from_file_location("check_schema", ROOT / "exercises" / "sql_schema" / "check_schema.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    results = module.run_checks()
    assert all(results.values()), [k for k, ok in results.items() if not ok]
