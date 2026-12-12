import re
from collections import defaultdict
from collections.abc import Callable
from types import MappingProxyType
from typing import TypeAlias

from libcst_code_mods.core.base_cst_transformer import BaseCstTransformer
from libcst_code_mods.core.base_cst_visitor import BaseCstVisitor
from libcst_code_mods.core.cst_rule import CstRule
from libcst_code_mods.core.refactoring_rule import RefactoringRule

RuleMapping: TypeAlias = defaultdict[type[RefactoringRule], dict[str, type[BaseCstTransformer | BaseCstVisitor]]]
RULE_MAPPING: RuleMapping = defaultdict(dict)
RULE_NAME_MAPPING: dict[type[RefactoringRule] | type[BaseCstTransformer] | type[BaseCstVisitor], str] = {}


def make_rule_mapping_immutable(rule_mapping: RuleMapping) -> MappingProxyType[type[RefactoringRule], CstRule]:
    return MappingProxyType({k: CstRule(**v) for k, v in rule_mapping.items()})


RULES: dict[str, type[RefactoringRule]] = {}


def register_rule(cls: type[RefactoringRule]) -> type[RefactoringRule]:
    RULES[_camel_to_snake(cls.__name__)] = cls
    return cls


def _camel_to_snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def register_rule_transformer(
    rule: type[RefactoringRule],
) -> Callable[..., type[BaseCstTransformer] | type[BaseCstVisitor]]:
    def wrapper(
        cls: type[BaseCstTransformer] | type[BaseCstVisitor],
    ) -> type[BaseCstTransformer] | type[BaseCstVisitor]:
        RULE_MAPPING[rule]["transformer_factory"] = cls
        return cls

    return wrapper


def register_rule_visitor(
    rule: type[RefactoringRule],
) -> Callable[..., type[BaseCstTransformer] | type[BaseCstVisitor]]:
    def wrapper(
        cls: type[BaseCstTransformer] | type[BaseCstVisitor],
    ) -> type[BaseCstTransformer] | type[BaseCstVisitor]:
        RULE_MAPPING[rule]["visitor_factory"] = cls
        RULE_NAME_MAPPING[cls] = _camel_to_snake(rule.__name__)
        RULE_NAME_MAPPING[rule] = _camel_to_snake(rule.__name__)
        return cls

    return wrapper
