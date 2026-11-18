import pytest
from hardware_dsl.ast import nodes as ast
from hardware_dsl.parser import DSLParseError


def shape(node):
    if isinstance(node, ast.BinaryExpression):
        return (node.operator, shape(node.left), shape(node.right))
    if isinstance(node, ast.UnaryExpression):
        return (node.operator, shape(node.operand))
    if isinstance(node, ast.GroupedExpression):
        return ('group', shape(node.expression))
    if isinstance(node, ast.Reference):
        return '.'.join(p.text for p in node.parts)
    return node.value


@pytest.mark.parametrize("source,expected", [
    ('1+2*3', ('+',1,('*',2,3))), ('10-3-2', ('-',('-',10,3),2)),
    ('8/4*2', ('*',('/',8,4),2)), ('(1+2)*3', ('*',('group',('+',1,2)),3)),
    ('-+Main.TDP*2', ('*',('-',('+','Main.TDP')),2)),
    ('Main.TDP-5 W', ('-','Main.TDP',5)), ('1+-2', ('+',1,('-',2))),
    ('1--2', ('-',1,('-',2))), ('-5 < 0', ('<',('-',5),0)),
    ('(A.X < B.Y) == true', ('==',('group',('<','A.X','B.Y')),True)),
])
def test_precedence(source, expected, expression):
    assert shape(expression(source)) == expected


@pytest.mark.parametrize("operator", ['+','-','*','/','==','!=','<','<=','>','>=','contains','in'])
def test_each_operator(operator, expression):
    node = expression('A.X ' + operator + ' B.Y')
    assert node.operator == operator
    assert shape(node.left) == 'A.X' and shape(node.right) == 'B.Y'


@pytest.mark.parametrize("text", ['A.X < B.Y < C.Z', 'A.X in [1] == true',
    'A.X > 0 && B.X > 0', 'A.X and B.X', 'A.X or B.X', 'not A.X'])
def test_chains_and_logical_operators_rejected(text, expression):
    with pytest.raises(DSLParseError):
        expression(text)


def test_array_sign_and_nested_object(expression):
    node = expression('[-5, {K: 1}]')
    assert isinstance(node.items[0], ast.NumberLiteral)
    assert node.items[0].lexeme == '-5'
    assert node.items[1].entries[0].key.text == 'K'
