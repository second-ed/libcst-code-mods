from __future__ import annotations

from collections.abc import Collection, Iterator, Sequence
from pathlib import Path
from typing import ClassVar

import attrs
import libcst as cst
import libcst.matchers as m
from libcst.metadata import CodeRange, PositionProvider

from libcst_code_mods.core.base_cst_visitor import BaseCstVisitor
from libcst_code_mods.core.diagnostics import AggregatedDiagnostic, Diagnostic
from libcst_code_mods.core.refactoring_rule import RefactoringRule
from libcst_code_mods.rules._cst_utils import has_docstring
from libcst_code_mods.rules._rule_mapping import register_rule, register_rule_visitor

MIN_BLOCK_SIZE = 2
# WET
MIN_OCCURRENCES = 3


@register_rule
@attrs.frozen
class IdentifyDuplicatedCode(RefactoringRule):
    min_block_size: int = 2
    max_block_size: int = 5
    top_n: int | None = None
    min_occurrences: int = MIN_OCCURRENCES

    def __attrs_post_init__(self) -> None:
        errs = []
        if self.min_block_size < MIN_BLOCK_SIZE:
            errs.append(f"{self.min_block_size = } must be at least {MIN_BLOCK_SIZE}")
        if self.max_block_size < self.min_block_size:
            errs.append(f"{self.max_block_size = } must be at least {self.min_block_size = }")
        if self.top_n is not None and self.top_n < 1:
            errs.append(f"{self.top_n = } must be at least 1")
        if errs:
            raise ValueError(f"Invalid args: {errs}")


@register_rule_visitor(IdentifyDuplicatedCode)
@attrs.define
class IdentifyDuplicatedCodeVisitor(BaseCstVisitor):
    METADATA_DEPENDENCIES: ClassVar[Collection[cst.metadata.ProviderT]] = (PositionProvider,)

    min_block_size: int
    max_block_size: int
    top_n: int | None
    min_occurrences: int

    def visit_FunctionDef(self, node: cst.FunctionDef) -> None:  # noqa: N802
        function_body = node.body
        if has_docstring(node) and m.matches(function_body, m.IndentedBlock()):
            function_body = function_body.with_changes(body=function_body.body[1:])

        for candidates in _iter_candidates(function_body):
            self._collect_candidate_blocks(candidates)

    def _collect_candidate_blocks(self, candidate: cst.IndentedBlock) -> None:
        statements = list(candidate.body)
        n_statements = len(statements)

        for block_size in range(self.min_block_size, min(self.max_block_size, n_statements) + 1):
            for start in range(n_statements - block_size + 1):
                block = tuple(statements[start : start + block_size])
                fingerprint, extraction_status = _analyse_block(block)
                if not extraction_status:
                    continue

                code_range = _code_range(self, block)
                self.context.setdefault("duplicated_code_blocks", []).append(
                    {
                        "fingerprint": fingerprint,
                        "block_size": block_size,
                        "path": str(Path(self.path).relative_to(self.root)),
                        "start_line": code_range.start.line,
                        "start_column": code_range.start.column,
                        "end_line": code_range.end.line,
                        "end_column": code_range.end.column,
                        "code": cst.Module(body=list(block)).code,
                    }
                )

    @classmethod
    def finalize_context(cls, rule: RefactoringRule, context: dict) -> list[AggregatedDiagnostic]:
        if not isinstance(rule, IdentifyDuplicatedCode):
            raise TypeError(
                f"IdentifyDuplicatedCodeVisitor requires an IdentifyDuplicatedCode rule object. Got: {rule = }"
            )

        groups: dict[tuple[str, int], list[dict[str, object]]] = {}
        for entry in context.get("duplicated_code_blocks", []):
            groups.setdefault((entry["fingerprint"], entry["block_size"]), []).append(entry)

        agg_diagnostics = []

        for (fingerprint, block_size), entries in groups.items():
            if len(entries) < rule.min_occurrences:
                continue

            diagnostics = tuple(
                sorted(
                    (
                        Diagnostic(
                            rule="identify_duplicated_code",
                            path=Path(entry["path"]),
                            code_range=CodeRange(
                                start=cst.metadata.CodePosition(entry["start_line"], entry["start_column"]),
                                end=cst.metadata.CodePosition(entry["end_line"], entry["end_column"]),
                            ),
                            code=entry["code"],
                        )
                        for entry in entries
                    ),
                    key=lambda diagnostic: (
                        diagnostic.path.as_posix(),
                        diagnostic.code_range.start.line,
                        diagnostic.code_range.start.column,
                        diagnostic.code_range.end.line,
                        diagnostic.code_range.end.column,
                    ),
                )
            )

            agg_diagnostics.append(
                AggregatedDiagnostic(
                    rule="identify_duplicated_code",
                    fingerprint=fingerprint,
                    block_size=block_size,
                    diagnostics=diagnostics,
                    extractable=True,
                    extraction_reason=None,
                )
            )

        agg_diagnostics.sort(
            key=lambda diagnostic: (-len(diagnostic.diagnostics), -diagnostic.block_size, diagnostic.fingerprint)
        )
        if rule.top_n:
            agg_diagnostics = agg_diagnostics[: rule.top_n]
        return agg_diagnostics


def _iter_candidates(node: cst.CSTNode) -> Iterator[cst.IndentedBlock]:
    if isinstance(node, (cst.FunctionDef, cst.ClassDef)):
        return
    if isinstance(node, cst.IndentedBlock):
        yield node
    for child in node.children:
        if isinstance(child, cst.CSTNode):
            yield from _iter_candidates(child)


def _code_range(visitor: BaseCstVisitor, block: tuple[cst.BaseStatement, ...]) -> CodeRange:
    start = visitor.get_metadata(PositionProvider, block[0])
    end = visitor.get_metadata(PositionProvider, block[-1])
    return CodeRange(start=start.start, end=end.end)


@attrs.frozen
class _Candidate:
    path: Path
    code_range: CodeRange
    block: tuple[cst.BaseStatement, ...]


def _analyse_block(block: tuple[cst.BaseStatement, ...]) -> tuple[str, bool]:
    transformer = _FingerprintTransformer()
    fingerprint = cst.Module(body=list(block)).visit(transformer).code

    if transformer.returns and not _has_single_final_return(block, transformer.returns):
        return fingerprint, False
    if transformer.has_yield:
        return fingerprint, False
    if transformer.has_break_or_continue and not any(
        isinstance(statement, (cst.For, cst.While)) for statement in block
    ):
        return fingerprint, False
    return fingerprint, True


def _has_single_final_return(block: tuple[cst.BaseStatement, ...], returns: Sequence[cst.Return]) -> bool:
    if len(returns) != 1 or not isinstance(block[-1], cst.SimpleStatementLine):
        return False
    return any(isinstance(statement, cst.Return) for statement in block[-1].body)


@attrs.define
class _FingerprintTransformer(cst.CSTTransformer):
    call_target_ids: set[int] = attrs.field(factory=set)
    keyword_ids: set[int] = attrs.field(factory=set)
    attribute_ids: set[int] = attrs.field(factory=set)
    names: dict[str, str] = attrs.field(factory=dict)
    returns: list[cst.Return] = attrs.field(factory=list)
    has_yield: bool = False
    has_break_or_continue: bool = False

    def visit_Call(self, node: cst.Call) -> bool:  # noqa: N802
        if isinstance(node.func, cst.Name):
            self.call_target_ids.add(id(node.func))
        elif isinstance(node.func, cst.Attribute):
            self.call_target_ids.add(id(node.func.attr))
        return True

    def visit_Arg(self, node: cst.Arg) -> bool:  # noqa: N802
        if node.keyword is not None:
            self.keyword_ids.add(id(node.keyword))
        return True

    def visit_Attribute(self, node: cst.Attribute) -> bool:  # noqa: N802
        self.attribute_ids.add(id(node.attr))
        return True

    def visit_Return(self, node: cst.Return) -> bool:  # noqa: N802
        self.returns.append(node)
        return True

    def visit_Yield(self, _node: cst.Yield) -> bool:  # noqa: N802
        self.has_yield = True
        return True

    def visit_Break(self, _node: cst.Break) -> bool:  # noqa: N802
        self.has_break_or_continue = True
        return True

    def visit_Continue(self, _node: cst.Continue) -> bool:  # noqa: N802
        self.has_break_or_continue = True
        return True

    def leave_Name(self, original_node: cst.Name, updated_node: cst.Name) -> cst.Name:  # noqa: N802
        if id(original_node) in self.call_target_ids or id(original_node) in self.keyword_ids:
            return updated_node
        if id(original_node) in self.attribute_ids:
            self.names.setdefault(original_node.value, f"__name_{len(self.names)}__")
            return updated_node
        if original_node.value in {"True", "False"}:
            return cst.Name("__literal_boolean__")
        if original_node.value == "None":
            return cst.Name("__literal_none__")
        return cst.Name(self.names.setdefault(original_node.value, f"__name_{len(self.names)}__"))

    def leave_Integer(self, _original_node: cst.Integer, _updated_node: cst.Integer) -> cst.Name:  # noqa: N802
        return cst.Name("__literal_integer__")

    def leave_Float(self, _original_node: cst.Float, _updated_node: cst.Float) -> cst.Name:  # noqa: N802
        return cst.Name("__literal_float__")

    def leave_SimpleString(  # noqa: N802
        self, original_node: cst.SimpleString, _updated_node: cst.SimpleString
    ) -> cst.Name:
        kind = "bytes" if original_node.value.lower().startswith(("b'", 'b"', "br'", 'br"', "rb'", 'rb"')) else "string"
        return cst.Name(f"__literal_{kind}__")

    def leave_FormattedString(  # noqa: N802
        self, _original_node: cst.FormattedString, _updated_node: cst.FormattedString
    ) -> cst.Name:
        return cst.Name("__literal_fstring__")

    def visit_ConcatenatedString(self, _node: cst.ConcatenatedString) -> bool:  # noqa: N802
        return False

    def leave_ConcatenatedString(  # noqa: N802
        self, _original_node: cst.ConcatenatedString, _updated_node: cst.ConcatenatedString
    ) -> cst.Name:
        return cst.Name("__literal_string__")
