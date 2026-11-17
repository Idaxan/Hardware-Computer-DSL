"""Prototype syntax probe for the *approved structural* Computer Hardware DSL grammar.
Not a production parser or semantic validator."""
from lark import Lark

GRAMMAR = r'''
?start: program
program: declaration*
declaration: ruleset | computer_model
ruleset: "Ruleset" IDENTIFIER "{" require_rule* "}"
computer_model: model_type STRING "{" model_item* "}"
model_type: "Desktop" | "Laptop" | "Server"
model_item: component | config_group | constraints_block
component: IDENTIFIER IDENTIFIER "{" property* "}"
property: IDENTIFIER ":" value
config_group: "Config" IDENTIFIER "{" config_item* "}"
config_item: property | config_option
config_option: IDENTIFIER "{" property* "}"
constraints_block: "Constraints" "{" (require_rule | apply_rule)* "}"
require_rule: "require" expression "else" STRING
apply_rule: "apply" IDENTIFIER
?value: STRING | NUMBER IDENTIFIER? -> quantity_value
       | "true" -> true_value | "false" -> false_value | "null" -> null_value
       | array | obj
array: "[" [value ("," value)*] "]"
obj: "{" [object_property ("," object_property)*] "}"
object_property: (IDENTIFIER | STRING) ":" value
?expression: comparison_expression
?comparison_expression: additive_expression (comparison_operator additive_expression)?
comparison_operator: "==" | "!=" | "<=" | ">=" | "<" | ">" | "contains" | "in"
?additive_expression: multiplicative_expression (("+"|"-") multiplicative_expression)*
?multiplicative_expression: unary_expression (("*"|"/") unary_expression)*
?unary_expression: ("+" | "-")* primary_expression
?primary_expression: literal | reference | "(" expression ")"
?literal: STRING | NUMBER IDENTIFIER? -> numeric_literal
        | "true" -> literal_true | "false" -> literal_false | "null" -> literal_null | array
reference: IDENTIFIER "." IDENTIFIER ("." IDENTIFIER)*
IDENTIFIER: /(?!Desktop\b|Laptop\b|Server\b|Config\b|Constraints\b|Ruleset\b|require\b|else\b|apply\b|contains\b|in\b|true\b|false\b|null\b)[A-Za-z_][A-Za-z0-9_]*/
STRING: /"(?:[^"\\\r\n]|\\.)*"/
NUMBER: /[+-]?(?:[0-9]+(?:\.[0-9]+)?)/
%import common.WS
%ignore WS
%ignore /\/\/[^\r\n]*/
%ignore /\/\*(.|\n|\r)*?\*\//
'''

cases = {
    'empty program': ('', True),
    'single fixed component': ('Desktop "D" { CPU MainCPU { Socket: "AM5" TDP: 120 W CoreCount: 8 } }', True),
    'forward ruleset': ('Desktop "D" { Constraints { apply PowerSafety } } Ruleset PowerSafety { require CPU.TDP <= 200 W else "Too hot" }', True),
    'simple option': ('Desktop "D" { Config CPU { minSelections: 1 maxSelections: 1 Ryzen9 { ModelRef: "cpu-001" Instance: "MainCPU" PriceDelta: 40 } } }', True),
    'bundle object array': ('Desktop "D" { Config MemoryUpgrade { DualChannel { Components: [{ModelRef: "ram-1", InstancePrefix: "RAM", Quantity: 2}, {ModelRef: "ssd-1", Instance: "SSD_1"}] PriceDelta: 50 } } }', True),
    'inline typed specs': ('Desktop "D" { Config CPU { CustomProcessor { Category: "CPU" Instance: "MainCPU" Specifications: {Socket: "AM5", CoreCount: 8, TDP: 120 W} PriceDelta: -5 } } }', True),
    'nested array and object': ('Desktop "D" { CPU A { Flags: [true, null, {Key: "X"}] } }', True),
    'complex expression': ('Ruleset Safety { require PSU.Wattage >= (CPU.TDP + GPU.TDP + 100 W) * 1.2 else "Power" }', True),
    'membership': ('Ruleset Fit { require Chassis.SupportedFormFactors contains Motherboard.FormFactor else "Fit" }', True),
    'legacy inline option shape': ('Desktop "D" { Config CPU { Intel_Core_i9 { Socket: "LGA1700" TDP: 253 PriceDelta: 0 } } }', True),
    'reserved word used as instance name': ('Desktop "D" { CPU true {} }', False),
    'reserved word used as ruleset name': ('Ruleset Desktop {}', False),
    'reserved word used as group name': ('Desktop "D" { Config require {} }', False),
    'missing property colon': ('Desktop "D" { CPU MainCPU { Socket "AM5" } }', False),
    'missing closing brace': ('Desktop "D" { CPU MainCPU { Socket: "AM5" }', False),
    'malformed array comma': ('Desktop "D" { CPU A { Memory: ["a" "b"] } }', False),
    'chained comparison': ('Ruleset R { require CPU.TDP < GPU.TDP < PSU.Wattage else "Bad" }', False),
    'unsupported logical and': ('Ruleset R { require CPU.TDP > 0 W && GPU.TDP > 0 W else "Bad" }', False),
    'bad object delimiter': ('Desktop "D" { CPU A { Spec: {Socket: "AM5" RAM: "DDR5"} } }', False),
    'semantic invalid quantity zero still parses': ('Desktop "D" { Config RAM { Two { ModelRef: "ram-001" Quantity: 0 } } }', True),
    'semantic invalid empty group still parses': ('Desktop "D" { Config RAM { } }', True),
}

parser = Lark(GRAMMAR, parser='earley', lexer='dynamic', ambiguity='resolve')
fails=[]
for name, (source, expected) in cases.items():
    try: parser.parse(source); actual=True; error=''
    except Exception as exc: actual=False; error=type(exc).__name__
    success= actual == expected
    if not success: fails.append((name,expected,actual,error))
    print(('PASS' if success else 'FAIL'), name, '->', 'accepted' if actual else 'rejected', error)
print(f'\nTOTAL: {len(cases)} cases; {len(cases)-len(fails)} matched; {len(fails)} mismatched')
if fails: print('Failures:',fails)
