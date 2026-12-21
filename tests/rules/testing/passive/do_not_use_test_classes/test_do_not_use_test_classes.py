from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.testing.passive.do_not_use_test_classes import DoNotUseTestClasses

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [DoNotUseTestClasses()],
            [
                {
                    "rule": "do_not_use_test_classes",
                    "path": "before/test_file_1.py",
                    "start_line": 1,
                    "start_col": 0,
                    "end_line": 3,
                    "end_col": 20,
                    "code": "class TestNumbers:\n    def test_positive(self) -> None:\n        assert 1 > 0",
                    "instead": "use a parametrized pytest function instead",
                }
            ],
        )
    ],
)
def test_do_not_use_test_classes(case_name, transformers, expected_diagnostics, adapter) -> None:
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
