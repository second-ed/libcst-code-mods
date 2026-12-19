from collections.abc import Callable, Collection
from fnmatch import fnmatchcase
from pathlib import Path
from types import MethodType
from typing import ClassVar, Self

import attrs
import libcst as cst
import libcst.matchers as m
from libcst.metadata import PositionProvider

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.core.base_cst_visitor import BaseCstVisitor


@attrs.define(slots=False)
class CustomDiagnosticVisitor(BaseCstVisitor):
    METADATA_DEPENDENCIES: ClassVar[Collection[cst.metadata.ProviderT]] = (PositionProvider,)

    rule: str
    matcher: m.BaseMatcherNode
    instead: str
    include: tuple[str, ...] = ()
    exclude: tuple[str, ...] = ()
    path_enabled: bool = attrs.field(default=False)

    @classmethod
    def new(  # noqa: PLR0913
        cls,
        path: str,
        root: Path,
        adapter: DuckDbAdapter,
        rule: str,
        matcher: m.BaseMatcherNode,
        instead: str,
        include: tuple[str, ...],
        exclude: tuple[str, ...],
        matcher_name: str,
    ) -> Self:
        instance = cls(path, adapter, {}, rule=rule, matcher=matcher, instead=instead, include=include, exclude=exclude)
        return _configure_visitor(instance, path, root, include, exclude, matcher_name)


def _configure_visitor(  # noqa: PLR0913
    visitor: CustomDiagnosticVisitor,
    path: str,
    root: Path,
    include: tuple[str, ...],
    exclude: tuple[str, ...],
    matcher_name: str,
) -> CustomDiagnosticVisitor:
    visitor.root = root
    visitor.path_enabled = _path_is_enabled(path=path, root=root, include=include, exclude=exclude)
    method_name = f"visit_{matcher_name}"
    setattr(visitor, method_name, MethodType(_make_visit_method(method_name), visitor))
    return visitor


def _path_is_enabled(path: str, root: Path, include: tuple[str, ...], exclude: tuple[str, ...]) -> bool:
    relative_path = Path(path).resolve().relative_to(root).as_posix()

    included = not include or any(fnmatchcase(relative_path, pattern) for pattern in include)
    excluded = any(fnmatchcase(relative_path, pattern) for pattern in exclude)

    return included and not excluded


def _make_visit_method(method_name: str) -> Callable[[CustomDiagnosticVisitor, cst.CSTNode], bool]:
    def on_visit(self: CustomDiagnosticVisitor, node: cst.CSTNode) -> bool:
        if self.path_enabled and m.matches(node, self.matcher):
            self.add_diagnostic(node, self.rule, self.instead)
        return True

    on_visit.__name__ = method_name
    return on_visit
