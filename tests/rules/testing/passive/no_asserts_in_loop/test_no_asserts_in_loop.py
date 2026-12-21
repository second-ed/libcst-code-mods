from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.testing.passive.no_asserts_in_loop import NoAssertsInLoop

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [NoAssertsInLoop()],
            [
                {
                    "rule": "no_asserts_in_loop",
                    "path": "before/test_file_1.py",
                    "start_line": 4,
                    "start_col": 4,
                    "end_line": 5,
                    "end_col": 21,
                    "code": "for i in range(n):\n    assert i >= 0",
                    "instead": "assert once against the entire iterable",
                }
            ],
        )
    ],
)
def test_no_asserts_in_loop(case_name, transformers, expected_diagnostics, adapter) -> None:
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
