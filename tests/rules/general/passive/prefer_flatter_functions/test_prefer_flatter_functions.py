from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.general.passive.prefer_flatter_functions import PreferFlatterFunctions

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [PreferFlatterFunctions()],
            [
                {
                    "rule": "prefer_flatter_functions",
                    "path": "before/file_1.py",
                    "start_line": 1,
                    "start_col": 0,
                    "end_line": 6,
                    "end_col": 24,
                    "code": "def function_with_four_nested_if_blocks(a: bool, b: bool, c: bool, d: bool) -> None:\n    if a:\n        if b:\n            if c:\n                if d:\n                    pass",
                    "instead": "Prefer simpler focused pure functions with no more than 3 nested indents. `function_with_four_nested_if_blocks` has 4.",
                },
                {
                    "rule": "prefer_flatter_functions",
                    "path": "before/file_1.py",
                    "start_line": 30,
                    "start_col": 4,
                    "end_line": 35,
                    "end_col": 28,
                    "code": "def nested_function_with_four_nested_if_blocks(a: bool, b: bool, c: bool, d: bool) -> None:\n    if a:\n        if b:\n            if c:\n                if d:\n                    pass",
                    "instead": "Prefer simpler focused pure functions with no more than 3 nested indents. `nested_function_with_four_nested_if_blocks` has 4.",
                },
            ],
        )
    ],
)
def test_prefer_flatter_functions(case_name, transformers, expected_diagnostics, adapter) -> None:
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
