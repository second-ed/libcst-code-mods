from pathlib import Path

import pytest

from libcst_code_mods.engine import multi_file_refactor
from libcst_code_mods.rules._rule_mapping import RULE_MAPPING, RULE_NAME_MAPPING
from libcst_code_mods.rules.pyspark.passive.avoid_single_partition_repartition import AvoidSinglePartitionRepartition

PARENT = Path(__file__).parent


@pytest.mark.parametrize(
    ("case_name", "transformers", "expected_diagnostics"),
    [
        pytest.param(
            "case_1",
            [AvoidSinglePartitionRepartition()],
            [
                {
                    "rule": "avoid_single_partition_repartition",
                    "path": "before/file_1.py",
                    "start_line": 10,
                    "start_col": 4,
                    "end_line": 10,
                    "end_col": 45,
                    "code": 'df.repartition(1).write.parquet("./blah")',
                    "instead": "This call forces 1 output partition. Remove it or use a partition count that matches the workload.",
                },
                {
                    "rule": "avoid_single_partition_repartition",
                    "path": "before/file_1.py",
                    "start_line": 14,
                    "start_col": 4,
                    "end_line": 14,
                    "end_col": 42,
                    "code": 'df.coalesce(1).write.parquet("./blah")',
                    "instead": "This call forces 1 output partition. Remove it or use a partition count that matches the workload.",
                },
            ],
        )
    ],
)
def test_avoid_single_partition_repartition(case_name, transformers, expected_diagnostics, adapter) -> None:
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
