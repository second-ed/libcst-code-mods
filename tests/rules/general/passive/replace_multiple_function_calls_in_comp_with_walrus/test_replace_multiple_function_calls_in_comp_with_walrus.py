from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING
from libcst_code_mods.rules.general.passive.replace_multiple_function_calls_in_comp_with_walrus import (
    ReplaceMultipleFunctionCallsInCompWithWalrus,
)
from tests.conftest import code_map_to_rows, diff_code_lfs, paths_to_rows, rows_to_lf

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers"), [pytest.param("case_1", [ReplaceMultipleFunctionCallsInCompWithWalrus()])]
)
def test_replace_multiple_function_calls_in_comp_with_walrus(case_name, transformers, adapter) -> None:
    usecase_root = f"{PARENT}/cases/{case_name}"
    before_paths = list(Path(f"{usecase_root}/before").rglob("**/*.py"))
    after_paths = list(Path(f"{usecase_root}/after").rglob("**/*.py"))

    refactored_code, _diagnostics = multi_file_refactor(
        usecase_root, before_paths, transformers, RULE_MAPPING, format_code=True, adapter=adapter
    )
    assert refactored_code
    assert (
        diff_code_lfs(
            rows_to_lf(paths_to_rows(after_paths, "expected"), usecase_root),
            rows_to_lf(code_map_to_rows(refactored_code, "actual"), usecase_root),
        )
        == {}
    )
