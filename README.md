# Arch

```mermaid
flowchart TD

A[RefactoringRule] --> B[RULE_MAPPING]
B --> C[CstRule]
C --> D[CstVisitor factory]
C --> E[CstTransformer factory]
F[CstContext]
F --> D
F --> E
D --> G[LibCST Visitor traversal]
G --> H[context.data populated]
E --> I[LibCST Transformer traversal]
H --> I
I --> L[Transformed CST Module]

%% notes
note1((Visitor writes facts)) --- H
note2((Transformer consumes facts)) --- I
note3((RULE_MAPPING binds rule to visitors and transformers)) --- B
```


# Repo map
```
├── .github
│   └── workflows
├── .libcst_code_mods_cache
├── .uv-cache
│   └── sdists-v10
├── docs
│   └── source
├── mock_package
│   ├── after
│   │   └── src
│   └── before
│       └── src
├── scripts
├── specs
├── src
│   └── libcst_code_mods
│       ├── adapters
│       │   └── sql
│       │       ├── _db_types
│       │       ├── config_cache
│       │       ├── context
│       │       ├── dependency
│       │       ├── diagnostic
│       │       ├── misc
│       │       └── repo_file
│       ├── core
│       ├── cst_builders
│       │   ├── primitives
│       │   └── testing
│       ├── cst_utils
│       ├── rules
│       │   ├── custom
│       │   ├── general                                                  # general python lints rather than specialised to a particular lib
│       │   │   ├── active                                               # active rules require user configuration before running and run on a subset of entities
│       │   │   └── passive                                              # passive rules don't require config and run whenever they see the pattern they alter
│       │   ├── pyspark                                                  # rules that are specific to pyspark
│       │   │   └── passive
│       │   └── testing
│       │       └── passive
│       └── v2
│           ├── config
│           ├── core
│           ├── cst_builders
│           ├── rules
│           │   ├── general
│           │   ├── pyspark
│           │   └── testing
│           └── visitors
├── tests
│   ├── adapters
│   ├── cst_utils
│   ├── rules
│   │   ├── custom
│   │   ├── general
│   │   │   ├── active
│   │   │   │   ├── add_guards_from_typehints
│   │   │   │   ├── add_kwargs
│   │   │   │   ├── add_logger_debugs_for_args
│   │   │   │   ├── convert_function_signature
│   │   │   │   ├── remove_kwargs_if_default_value
│   │   │   │   ├── reorder_functions
│   │   │   │   └── reorder_params
│   │   │   └── passive
│   │   │       ├── assignment_then_guard_to_walrus
│   │   │       ├── bitwise_condition_to_boolean
│   │   │       ├── dataclasses_should_be_frozen
│   │   │       ├── dataclasses_should_have_slots
│   │   │       ├── do_not_use_assertions
│   │   │       ├── do_not_use_private_functions_in_another_module
│   │   │       ├── do_not_use_staticmethod
│   │   │       ├── function_should_be_private
│   │   │       ├── identify_duplicated_code
│   │   │       ├── identify_pure_functions
│   │   │       ├── inline_short_single_use_variables
│   │   │       ├── invert_guards
│   │   │       ├── invert_loop_guards
│   │   │       ├── method_does_not_use_self
│   │   │       ├── prefer_flatter_functions
│   │   │       ├── prefer_simpler_functions
│   │   │       ├── prefer_smaller_functions
│   │   │       ├── replace_multiple_function_calls_in_comp_with_walrus
│   │   │       ├── replace_mutable_defaults_with_guard_clause
│   │   │       ├── replace_nested_list_comps_with_linear_gen_exps
│   │   │       ├── replace_single_use_list_comp_with_generator
│   │   │       └── simplify_boolean_operations
│   │   ├── pyspark
│   │   │   └── passive
│   │   │       ├── avoid_single_partition_repartition
│   │   │       ├── no_collect_inside_loop
│   │   │       ├── replace_multiple_with_column_calls
│   │   │       ├── replace_multiple_with_column_renamed_calls
│   │   │       ├── replace_with_column_in_for_loop
│   │   │       └── replace_with_column_renamed_in_for_loop
│   │   └── testing
│   │       ├── active
│   │       │   └── create_test
│   │       └── passive
│   │           ├── assert_against_full_object
│   │           ├── do_not_use_magic_mock
│   │           ├── do_not_use_test_classes
│   │           ├── do_not_use_unittest
│   │           ├── no_asserts_in_loop
│   │           ├── no_conditional_branches_in_tests
│   │           └── parametrize_similar_tests
│   └── test_examples
└── tickets

(generated with repo-mapper-rs)
::
```
