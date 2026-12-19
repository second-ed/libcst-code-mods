from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "custom_rules", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            {
                "no_print": {
                    "matcher": {"type": "Call", "func": {"type": "Name", "value": "print"}},
                    "instead": "use the project logger",
                }
            },
            [
                {
                    "rule": "no_print",
                    "path": "before/file_1.py",
                    "start_line": 1,
                    "start_col": 0,
                    "end_line": 1,
                    "end_col": 13,
                    "code": 'print("blah")',
                    "instead": "use the project logger",
                }
            ],
        )
    ],
)
def test_custom_diagnostic_visitor(case_name, custom_rules, expected_diagnostics, adapter) -> None:
    usecase_root = f"{PARENT}/cases/{case_name}"
    before_paths = list(Path(f"{usecase_root}/before").rglob("**/*.py"))

    refactored_code, _finalised_diagnostics = multi_file_refactor(
        usecase_root, before_paths, [], RULE_MAPPING, custom_rules=custom_rules, format_code=True, adapter=adapter
    )
    assert not refactored_code
    assert (
        adapter.get_diagnostics(list(map(str, before_paths)), list(custom_rules), usecase_root) == expected_diagnostics
    )
    assert adapter.get_context(list(map(str, before_paths)), list(custom_rules)) == []
