# repo-map-desc: main entrypoint to the code mods
from __future__ import annotations

from collections.abc import Iterable, Sequence
from pathlib import Path
from types import MappingProxyType

import libcst as cst
from libcst.metadata import FullRepoManager

from libcst_code_mods.adapters.duck_db_adapter import DuckDbAdapter
from libcst_code_mods.constants import METADATA_DEPS
from libcst_code_mods.core.base_cst_visitor import BaseCstVisitor
from libcst_code_mods.core.cst_rule import CstRule
from libcst_code_mods.core.refactoring_rule import RefactoringRule
from libcst_code_mods.roots_config import RootsConfig
from libcst_code_mods.rules._rule_mapping import (
    RULE_MAPPING,
    RULE_NAME_MAPPING,
    RuleMapping,
    make_rule_mapping_immutable,
)
from libcst_code_mods.rules.custom.parse import parse_custom_rule_visitors
from libcst_code_mods.utils import black_format
from libcst_code_mods.visitors.dependency_visitor import DependencyVisitor


def multi_file_refactor(  # noqa: PLR0913
    root: Path | str,
    paths: Sequence[Path],
    refactoring_rules: Sequence[RefactoringRule],
    rule_mapping: RuleMapping | None = None,
    *,
    custom_rules: dict | None = None,
    fix: bool = True,
    format_code: bool = False,
    adapter: DuckDbAdapter,
) -> tuple[dict[Path, str], list[dict[str, object]]]:
    rule_mapping = rule_mapping if rule_mapping is not None else RULE_MAPPING
    custom_rules = custom_rules if custom_rules is not None else {}

    manager = _get_manager(str(root), paths)
    rule_names = [RULE_NAME_MAPPING[type(r)] for r in refactoring_rules]
    adapter.delete_context(list(paths), rule_names)
    adapter.delete_dependencies(list(paths))
    dependency_visitor = DependencyVisitor(adapter, RootsConfig.new(Path(root)))

    immutable_rule_mapping: MappingProxyType[type[RefactoringRule], CstRule] = make_rule_mapping_immutable(rule_mapping)
    native_visitors = [
        visitor_factory.new(adapter, **refactoring_rule.to_dict())
        for refactoring_rule in refactoring_rules
        if (visitor_factory := immutable_rule_mapping[type(refactoring_rule)].visitor_factory) is not None
    ]

    for path in paths:
        _collect_context(
            manager=manager,
            native_visitors=native_visitors,
            custom_rules=custom_rules,
            root=Path(root).resolve(),
            path=str(path),
            adapter=adapter,
            dependency_visitor=dependency_visitor,
        )

    finalised_diagnostics: list[dict[str, object]] = []
    finalised_contexts: dict[type[RefactoringRule], dict[str, object]] = {}

    for refactoring_rule in refactoring_rules:
        if (visitor_factory := immutable_rule_mapping[type(refactoring_rule)].visitor_factory) is None:
            continue

        rule_name = RULE_NAME_MAPPING[type(refactoring_rule)]
        context = _merge_contexts(adapter.get_context(list(paths), [rule_name]))
        finalised_contexts[type(refactoring_rule)] = context
        finalised_diagnostics.extend(
            diagnostic.to_dict() for diagnostic in visitor_factory.finalize_context(refactoring_rule, context)
        )

    if not fix:
        return {}, finalised_diagnostics

    return (
        _run_transformers(
            paths,
            refactoring_rules,
            immutable_rule_mapping,
            manager,
            adapter,
            finalised_contexts,
            format_code=format_code,
        ),
        finalised_diagnostics,
    )


def _run_transformers(  # noqa: PLR0913
    paths: Sequence[Path],
    refactoring_rules: Sequence[RefactoringRule],
    immutable_rule_mapping: MappingProxyType[type[RefactoringRule], CstRule],
    manager: FullRepoManager,
    adapter: DuckDbAdapter,
    finalised_contexts: dict[type[RefactoringRule], dict[str, object]],
    *,
    format_code: bool,
) -> dict[Path, str]:
    refactored_code = {}

    for path in paths:
        str_path = str(path)
        wrapper = manager.get_metadata_wrapper_for_path(str_path)
        original_code = wrapper.module.code

        for refactoring_rule in refactoring_rules:
            if (cst_rule := immutable_rule_mapping[type(refactoring_rule)]).transformer_factory is None:
                continue

            rule_name = RULE_NAME_MAPPING[type(refactoring_rule)]
            records = adapter.get_context(list(paths), [rule_name])
            if not any(record["path"] == str_path for record in records):
                continue

            context = finalised_contexts.get(type(refactoring_rule), _merge_contexts(records))

            module = wrapper.visit(cst_rule.transformer_factory.from_context(refactoring_rule, context))
            wrapper = cst.MetadataWrapper(module, cache=wrapper._cache)  # noqa: SLF001

        if (new_code := wrapper.module.code) != original_code:
            refactored_code[path] = black_format(new_code) if format_code else new_code

    return refactored_code


def _collect_context(  # noqa: PLR0913
    manager: FullRepoManager,
    native_visitors: Sequence[BaseCstVisitor],
    root: Path,
    path: str,
    custom_rules: dict,
    adapter: DuckDbAdapter,
    dependency_visitor: DependencyVisitor,
) -> None:
    wrapper = manager.get_metadata_wrapper_for_path(path)
    _visit_dependencies(wrapper, dependency_visitor, Path(path))
    visitors = _prepare_visitors(native_visitors, custom_rules, path, root, adapter)
    wrapper.visit_batched(visitors)
    _finish_visitors(native_visitors)


def _visit_dependencies(wrapper: cst.MetadataWrapper, visitor: DependencyVisitor, path: Path) -> None:
    visitor.set_file(path)
    wrapper.visit(visitor)


def _prepare_visitors(
    native_visitors: Sequence[BaseCstVisitor], custom_rules: dict, path: str, root: Path, adapter: DuckDbAdapter
) -> list[BaseCstVisitor]:
    for visitor in native_visitors:
        visitor.set_file(Path(path), root, RULE_NAME_MAPPING[type(visitor)])
    custom_visitors = parse_custom_rule_visitors(custom_rules, path, root, adapter) if custom_rules else []
    return [*native_visitors, *custom_visitors]


def _finish_visitors(visitors: Sequence[BaseCstVisitor]) -> None:
    for visitor in visitors:
        visitor.finish_file(RULE_NAME_MAPPING[type(visitor)])


def _merge_contexts(records: Sequence[dict[str, object]]) -> dict[str, object]:
    merged: dict[str, object] = {}
    for record in records:
        _merge_context(merged, record["context"])
    return merged


def _merge_context(merged: dict[str, object], context: dict[str, object]) -> None:
    for key, value in context.items():
        existing = merged.get(key)
        if isinstance(value, dict) and isinstance(existing, dict):
            merged[key] = {**existing, **value}
        elif isinstance(value, list) and isinstance(existing, list):
            merged[key] = [*existing, *value]
        else:
            merged[key] = value


def _get_manager(root: str, paths: Iterable[Path] | None = None) -> FullRepoManager:
    paths = paths if paths is not None else Path(root).rglob("**/*.py")
    return FullRepoManager(root, paths=list(map(str, paths)), providers=METADATA_DEPS)
