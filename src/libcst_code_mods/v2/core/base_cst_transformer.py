from __future__ import annotations

from collections.abc import Collection, Mapping
from typing import ClassVar, Self

import attrs
import libcst as cst

from libcst_code_mods.v2.core.refactoring_rule import RefactoringRule


class BaseMetadataTransformer(cst.CSTTransformer):
    METADATA_DEPENDENCIES: ClassVar[Collection[cst.metadata.ProviderT]] = ()


@attrs.define
class BaseCstTransformer(BaseMetadataTransformer):
    @classmethod
    def from_context(cls, rule: RefactoringRule, context: Mapping[str, object]) -> Self:
        values = {**attrs.asdict(rule), **context}
        filtered = {field.name: values[field.name] for field in attrs.fields(cls) if field.name in values}
        return cls(**filtered)
