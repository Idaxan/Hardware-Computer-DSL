"""Fixed language tokens; hardware categories are deliberately absent."""

KEYWORDS = {
    "Desktop": "DESKTOP", "Laptop": "LAPTOP", "Server": "SERVER",
    "Config": "CONFIG", "Constraints": "CONSTRAINTS", "Ruleset": "RULESET",
    "require": "REQUIRE", "else": "ELSE", "apply": "APPLY",
    "contains": "CONTAINS", "in": "IN", "true": "TRUE",
    "false": "FALSE", "null": "NULL",
}

PUNCTUATION = {
    "LBRACE": "{", "RBRACE": "}", "LBRACKET": "[", "RBRACKET": "]",
    "LPAR": "(", "RPAR": ")", "COLON": ":", "COMMA": ",", "DOT": ".",
    "PLUS": "+", "MINUS": "-", "STAR": "*", "SLASH": "/",
    "EQ": "==", "NE": "!=", "LE": "<=", "GE": ">=", "LT": "<", "GT": ">",
}


def token_label(kind: str) -> str:
    labels = {**PUNCTUATION, **{v: k for k, v in KEYWORDS.items()},
              "IDENTIFIER": "identifier", "PROPERTY_NAME": "property name",
              "STRING": "quoted string", "UNSIGNED_NUMBER": "number"}
    return labels.get(kind, kind)
