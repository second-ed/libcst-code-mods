from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.testing.passive.assert_against_full_object import AssertAgainstFullObject

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [AssertAgainstFullObject()],
            [
                {
                    "rule": "assert_against_full_object",
                    "path": "before/test_file_1.py",
                    "start_line": 7,
                    "start_col": 4,
                    "end_line": 9,
                    "end_col": 33,
                    "code": "\nassert obj.a == 1\nassert obj.b == 2\nassert obj.thing == [1, 2, 3]\n",
                    "instead": "Assert against the entire object, not one of its attributes or subscripts.",
                },
                {
                    "rule": "assert_against_full_object",
                    "path": "before/test_file_1.py",
                    "start_line": 15,
                    "start_col": 4,
                    "end_line": 17,
                    "end_col": 36,
                    "code": '\nassert obj["a"] == 1\nassert obj["b"] == 2\nassert obj["thing"] == [1, 2, 3]\n',
                    "instead": "Assert against the entire object, not one of its attributes or subscripts.",
                },
            ],
        )
    ],
)
def test_assert_against_full_object(case_name, transformers, expected_diagnostics, adapter) -> None:
    usecase_root = f"{PARENT}/cases/{case_name}"
    before_paths = list(Path(f"{usecase_root}/before").rglob("**/*.py"))

    refactored_code, _diagnostics = multi_file_refactor(
        usecase_root, before_paths, transformers, RULE_MAPPING, format_code=True, adapter=adapter
    )
    assert not refactored_code
    assert (
        adapter.get_diagnostics(
            list(map(str, before_paths)), [RULE_NAME_MAPPING[type(t)] for t in transformers], usecase_root
        )
        == expected_diagnostics
    )
