from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.general.passive.prefer_simpler_functions import PreferSimplerFunctions

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [PreferSimplerFunctions(branch_limit=2)],
            [
                {
                    "rule": "prefer_simpler_functions",
                    "path": "before/file_1.py",
                    "start_line": 9,
                    "start_col": 0,
                    "end_line": 17,
                    "end_col": 12,
                    "code": "def function_with_three_decisions() -> None:\n    if condition_a:\n        pass\n\n    for item in items:\n        pass\n\n    while condition_b:\n        pass",
                    "instead": "Prefer simpler focused pure functions with no more than 2 branches. `function_with_three_decisions` has 3.",
                },
                {
                    "rule": "prefer_simpler_functions",
                    "path": "before/file_1.py",
                    "start_line": 20,
                    "start_col": 0,
                    "end_line": 26,
                    "end_col": 12,
                    "code": "def function_with_three_if_statements() -> None:\n    if condition_a:\n        pass\n    if condition_b:\n        pass\n    if condition_c:\n        pass",
                    "instead": "Prefer simpler focused pure functions with no more than 2 branches. `function_with_three_if_statements` has 3.",
                },
                {
                    "rule": "prefer_simpler_functions",
                    "path": "before/file_1.py",
                    "start_line": 29,
                    "start_col": 0,
                    "end_line": 35,
                    "end_col": 12,
                    "code": "def function_with_three_for_statements() -> None:\n    for item in items_a:\n        pass\n    for item in items_b:\n        pass\n    for item in items_c:\n        pass",
                    "instead": "Prefer simpler focused pure functions with no more than 2 branches. `function_with_three_for_statements` has 3.",
                },
                {
                    "rule": "prefer_simpler_functions",
                    "path": "before/file_1.py",
                    "start_line": 38,
                    "start_col": 0,
                    "end_line": 44,
                    "end_col": 12,
                    "code": "def function_with_three_while_statements() -> None:\n    while condition_a:\n        pass\n    while condition_b:\n        pass\n    while condition_c:\n        pass",
                    "instead": "Prefer simpler focused pure functions with no more than 2 branches. `function_with_three_while_statements` has 3.",
                },
                {
                    "rule": "prefer_simpler_functions",
                    "path": "before/file_1.py",
                    "start_line": 47,
                    "start_col": 0,
                    "end_line": 51,
                    "end_col": 31,
                    "code": "def function_with_four_if_expressions() -> None:\n    a = 1 if condition_a else 0\n    b = 1 if condition_b else 0\n    c = 1 if condition_c else 0\n    d = 1 if condition_d else 0",
                    "instead": "Prefer simpler focused pure functions with no more than 2 branches. `function_with_four_if_expressions` has 4.",
                },
                {
                    "rule": "prefer_simpler_functions",
                    "path": "before/file_1.py",
                    "start_line": 54,
                    "start_col": 0,
                    "end_line": 73,
                    "end_col": 12,
                    "code": "def function_with_four_except_handlers() -> None:\n    try:\n        pass\n    except ValueError:\n        pass\n\n    try:\n        pass\n    except TypeError:\n        pass\n\n    try:\n        pass\n    except RuntimeError:\n        pass\n\n    try:\n        pass\n    except Exception:\n        pass",
                    "instead": "Prefer simpler focused pure functions with no more than 2 branches. `function_with_four_except_handlers` has 4.",
                },
                {
                    "rule": "prefer_simpler_functions",
                    "path": "before/file_1.py",
                    "start_line": 76,
                    "start_col": 0,
                    "end_line": 88,
                    "end_col": 16,
                    "code": "def function_with_match_cases() -> None:\n    match value:\n        case 1:\n            pass\n    match value:\n        case 2:\n            pass\n    match value:\n        case 3:\n            pass\n    match value:\n        case 4:\n            pass",
                    "instead": "Prefer simpler focused pure functions with no more than 2 branches. `function_with_match_cases` has 4.",
                },
                {
                    "rule": "prefer_simpler_functions",
                    "path": "before/file_1.py",
                    "start_line": 91,
                    "start_col": 0,
                    "end_line": 100,
                    "end_col": 16,
                    "code": "def triggers_for_single_match_with_multiple_cases() -> None:\n    match value:\n        case 1:\n            pass\n        case 2:\n            pass\n        case 3:\n            pass\n        case 4:\n            pass",
                    "instead": "Prefer simpler focused pure functions with no more than 2 branches. `triggers_for_single_match_with_multiple_cases` has 4.",
                },
                {
                    "rule": "prefer_simpler_functions",
                    "path": "before/file_1.py",
                    "start_line": 103,
                    "start_col": 0,
                    "end_line": 104,
                    "end_col": 39,
                    "code": "def function_with_multiple_ands_and_ors() -> None:\n    thing = (a and b and (c or d)) or e",
                    "instead": "Prefer simpler focused pure functions with no more than 2 branches. `function_with_multiple_ands_and_ors` has 4.",
                },
            ],
        )
    ],
)
def test_prefer_simpler_functions(case_name, transformers, expected_diagnostics, adapter) -> None:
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
