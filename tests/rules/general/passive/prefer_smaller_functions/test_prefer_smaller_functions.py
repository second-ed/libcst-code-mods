from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.general.passive.prefer_smaller_functions import PreferSmallerFunctions

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [PreferSmallerFunctions(statement_limit=2)],
            [
                {
                    "rule": "prefer_smaller_functions",
                    "path": "before/file_1.py",
                    "start_line": 10,
                    "start_col": 0,
                    "end_line": 13,
                    "end_col": 9,
                    "code": "def function_with_three_statements() -> None:\n    x = 0\n    y = 1\n    z = 2",
                    "instead": "Prefer smaller focused pure functions with no more than 2 statements. `function_with_three_statements` has 3.",
                }
            ],
        )
    ],
)
def test_prefer_smaller_functions(case_name, transformers, expected_diagnostics, adapter) -> None:
    usecase_root = f"{PARENT}/cases/{case_name}"
    before_paths = list(Path(f"{usecase_root}/before").rglob("**/*.py"))

    refactored_code, _finalised_diagnostics = multi_file_refactor(
        usecase_root, before_paths, transformers, RULE_MAPPING, format_code=True, adapter=adapter
    )
    assert not refactored_code
    assert (
        adapter.get_diagnostics(
            list(map(str, before_paths)), [RULE_NAME_MAPPING[type(t)] for t in transformers], usecase_root
        )
        == expected_diagnostics
    )
