from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.testing.passive.do_not_use_magic_mock import DoNotUseMagicMock

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostic"),
    [
        pytest.param(
            "case_1",
            [DoNotUseMagicMock()],
            [
                {
                    "rule": "do_not_use_magic_mock",
                    "path": "before/test_file_1.py",
                    "start_line": 5,
                    "start_col": 11,
                    "end_line": 5,
                    "end_col": 22,
                    "code": "MagicMock()",
                    "instead": "Refactor for testability. Move I/O to the system boundary. Inject dependencies. Use small test doubles instead of MagicMock",
                }
            ],
        )
    ],
)
def test_do_not_use_magic_mock(case_name, transformers, expected_diagnostic, adapter) -> None:
    usecase_root = f"{PARENT}/cases/{case_name}"
    before_paths = list(Path(f"{usecase_root}/before").rglob("**/*.py"))
    _after_paths = list(Path(f"{usecase_root}/after").rglob("**/*.py"))

    refactored_code, _finalised_diagnostics = multi_file_refactor(
        usecase_root, before_paths, transformers, RULE_MAPPING, format_code=True, adapter=adapter
    )
    assert not refactored_code
    assert (
        adapter.get_diagnostics(
            list(map(str, before_paths)), [RULE_NAME_MAPPING[type(t)] for t in transformers], usecase_root
        )
        == expected_diagnostic
    )
