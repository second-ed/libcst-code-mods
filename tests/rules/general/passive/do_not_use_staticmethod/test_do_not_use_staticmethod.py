from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.general.passive.do_not_use_staticmethod import DoNotUseStaticmethod

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [DoNotUseStaticmethod()],
            [
                {
                    "rule": "do_not_use_staticmethod",
                    "path": "before/file_1.py",
                    "start_line": 3,
                    "start_col": 4,
                    "end_line": 4,
                    "end_col": 20,
                    "code": "@staticmethod\ndef should_catch_this_staticmethod(x: int, y: int) -> int:\n    return x + y",
                    "instead": "use a free floating function if the method doesn't need to be attached to the object",
                }
            ],
        )
    ],
)
def test_do_not_use_staticmethod(case_name, transformers, expected_diagnostics, adapter) -> None:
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
