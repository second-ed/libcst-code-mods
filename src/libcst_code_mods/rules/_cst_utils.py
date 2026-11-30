from collections.abc import Callable

import libcst as cst
import libcst.matchers as m

from libcst_code_mods.core.base_cst_transformer import BaseCstTransformer
from libcst_code_mods.core.base_cst_visitor import BaseCstVisitor
from libcst_code_mods.cst_utils.matchers import DOCSTRING


def normalise(node: cst.CSTNode | None) -> str:
    return cst.Module([]).code_for_node(node)


def visit_for_if_matches(
    visitor: BaseCstVisitor, node: cst.For, matcher: m.BaseMatcherNode, visit_for: Callable[[cst.For], bool | None]
) -> bool | None:
    if m.matches(node, matcher):
        visitor.context.paths.add(visitor.path)
    return visit_for(node)


def is_part_of_call_chain(visitor: BaseCstVisitor | BaseCstTransformer, node: cst.Call) -> bool:
    parent = visitor.get_metadata(cst.metadata.ParentNodeProvider, node)
    while m.matches(parent, m.Attribute()):
        parent = visitor.get_metadata(cst.metadata.ParentNodeProvider, parent)
    return m.matches(parent, m.Call())


def invert_condition(expr: cst.BaseExpression) -> cst.BaseExpression:
    if m.matches(expr, m.UnaryOperation(m.Not())):
        return expr.expression

    if m.matches(expr, m.Comparison()):
        return _invert_comparison(expr)

    return cst.UnaryOperation(operator=cst.Not(), expression=expr)


COMPARISON_INVERSES = {
    cst.Equal: cst.NotEqual,
    cst.NotEqual: cst.Equal,
    cst.Is: cst.IsNot,
    cst.IsNot: cst.Is,
    cst.In: cst.NotIn,
    cst.NotIn: cst.In,
    cst.GreaterThan: cst.LessThanEqual,
    cst.GreaterThanEqual: cst.LessThan,
    cst.LessThan: cst.GreaterThanEqual,
    cst.LessThanEqual: cst.GreaterThan,
}


def _invert_comparison(expr: cst.Comparison) -> cst.BaseExpression:
    if len(expr.comparisons) != 1:
        return cst.UnaryOperation(operator=cst.Not(), expression=expr)

    target = expr.comparisons[0]

    if (inverse := COMPARISON_INVERSES.get(type(target.operator))) is None:
        return cst.UnaryOperation(operator=cst.Not(), expression=expr)

    return expr.with_changes(comparisons=[target.with_changes(operator=inverse())])


def extract_docstring_node_and_idx(
    node: cst.FunctionDef,
) -> tuple[tuple[cst.BaseStatement | cst.BaseSmallStatement] | tuple, int]:
    if has_docstring(node):
        return (node.body.body[0],), 1
    return (), 0


def has_docstring(node: cst.FunctionDef) -> bool:
    if not node.body.body:
        return False

    return m.matches(node.body.body[0], DOCSTRING)


def prepend_comment_to_function(node: cst.FunctionDef, text: str) -> cst.FunctionDef:
    first_statement = node.body.body[0]
    comment = f"# {text}"
    if any(
        m.matches(line, m.EmptyLine(comment=m.Comment())) and line.comment.value == comment
        for line in first_statement.leading_lines
    ):
        return node

    classification = cst.EmptyLine(indent=True, comment=cst.Comment(comment))
    return node.with_changes(
        body=node.body.with_changes(
            body=[
                first_statement.with_changes(leading_lines=[classification, *first_statement.leading_lines]),
                *node.body.body[1:],
            ]
        )
    )


def get_fqn(cls: BaseCstVisitor | BaseCstTransformer, node: cst.CSTNode) -> str | None:
    if not (qualified_names := cls.get_metadata(cst.metadata.FullyQualifiedNameProvider, node, set())):
        return None

    fqn = next(iter(qualified_names))

    if not isinstance(fqn, cst.metadata.QualifiedName):
        return None

    return fqn.name.lstrip(".")
