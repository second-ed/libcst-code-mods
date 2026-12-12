from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.testing.passive.no_conditional_branches_in_tests import NoConditionalBranchesInTests

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [NoConditionalBranchesInTests()],
            [
                {
                    "rule": "no_conditional_branches_in_tests",
                    "path": "before/test_file_1.py",
                    "start_line": 6,
                    "start_col": 4,
                    "end_line": 9,
                    "end_col": 20,
                    "code": "if a:\n    res = 1 == 1\nelse:\n    res = 1 == 0",
                    "instead": "Replace the conditional with separate test cases or parametrized inputs so each behavior is tested directly.",
                },
                {
                    "rule": "no_conditional_branches_in_tests",
                    "path": "before/test_file_1.py",
                    "start_line": 14,
                    "start_col": 4,
                    "end_line": 15,
                    "end_col": 18,
                    "code": "if a:\n    result = 1",
                    "instead": "Replace the conditional with separate test cases or parametrized inputs so each behavior is tested directly.",
                },
                {
                    "rule": "no_conditional_branches_in_tests",
                    "path": "before/test_file_1.py",
                    "start_line": 19,
                    "start_col": 4,
                    "end_line": 24,
                    "end_col": 18,
                    "code": "if a:\n    result = 1\nelif b:\n    result = 2\nelse:\n    result = 3",
                    "instead": "Replace the conditional with separate test cases or parametrized inputs so each behavior is tested directly.",
                },
            ],
        )
    ],
)
def test_no_conditional_branches_in_tests(case_name, transformers, expected_diagnostics, adapter) -> None:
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
