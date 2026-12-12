from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING
from libcst_code_mods.rules.general.passive.do_not_use_private_functions_in_another_module import (
    DoNotUsePrivateFunctionsInAnotherModule,
)

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [DoNotUsePrivateFunctionsInAnotherModule()],
            [
                {
                    "rule": "do_not_use_private_functions_in_another_module",
                    "path": "before/file_2.py",
                    "start_line": 4,
                    "start_col": 9,
                    "end_line": 4,
                    "end_col": 29,
                    "code": "_private_function(1)",
                    "instead": "Use an equivalent public function. If none exists, make this function public and update its references",
                }
            ],
        ),
        pytest.param(
            "case_2",
            [DoNotUsePrivateFunctionsInAnotherModule()],
            [
                {
                    "rule": "do_not_use_private_functions_in_another_module",
                    "path": "before/file_2.py",
                    "start_line": 4,
                    "start_col": 9,
                    "end_line": 4,
                    "end_col": 23,
                    "code": "public_name(1)",
                    "instead": "Use an equivalent public function. If none exists, make this function public and update its references",
                }
            ],
        ),
        pytest.param(
            "case_3",
            [DoNotUsePrivateFunctionsInAnotherModule()],
            [
                {
                    "rule": "do_not_use_private_functions_in_another_module",
                    "path": "before/file_2.py",
                    "start_line": 4,
                    "start_col": 9,
                    "end_line": 4,
                    "end_col": 36,
                    "code": "module._private_function(1)",
                    "instead": "Use an equivalent public function. If none exists, make this function public and update its references",
                }
            ],
        ),
        pytest.param("case_4", [DoNotUsePrivateFunctionsInAnotherModule()], []),
    ],
)
def test_do_not_use_private_functions_in_another_module(case_name, transformers, expected_diagnostics, adapter) -> None:
    usecase_root = f"{PARENT}/cases/{case_name}"
    before_paths = list(Path(f"{usecase_root}/before").rglob("**/*.py"))

    refactored_code, _finalised_diagnostics = multi_file_refactor(
        usecase_root, before_paths, transformers, RULE_MAPPING, format_code=True, adapter=adapter
    )
    assert not refactored_code
    assert (
        adapter.get_diagnostics(
            list(map(str, before_paths)), ["do_not_use_private_functions_in_another_module"], usecase_root
        )
        == expected_diagnostics
    )
