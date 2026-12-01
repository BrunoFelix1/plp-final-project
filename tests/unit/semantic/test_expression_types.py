"""Testes da checagem de tipos de expressões (ticket 013; Tucker §6.1-6.3, A.5-A.6).

Cobrem folhas (literais, variáveis, arrays), operadores, conversões explícitas e
a acumulação de erros (D-12). Cada teste liga-se a um "Pronto quando" do ticket.
"""

from clite.ast import nodes
from clite.semantic.checker import TypeChecker
from clite.symbols import SymbolTable

# Posições de amostra: constantes nomeadas (regra de números mágicos).
OPERATOR_LINE = 3
OPERATOR_COLUMN = 6
REFERENCE_LINE = 2
REFERENCE_COLUMN = 5
INDEX_LINE = 2
INDEX_COLUMN = 3
ARRAY_SIZE = 10
FIRST_INDEX = 1
LEFT_OPERAND = 2
RIGHT_OPERAND = 3
FLOAT_OPERAND = 1.5


def _checker_with(*declarations: nodes.Declaration) -> TypeChecker:
    """Checker sobre uma tabela com as declarações informadas (escopo único, D-06)."""
    table = SymbolTable()
    for declaration in declarations:
        table.declare(declaration)
    return TypeChecker(table)


def _int(value: int = 1, line: int = 0, column: int = 0) -> nodes.IntLiteral:
    return nodes.IntLiteral(value=value, line=line, column=column)


def _float(value: float = FLOAT_OPERAND, line: int = 0, column: int = 0) -> nodes.FloatLiteral:
    return nodes.FloatLiteral(value=value, line=line, column=column)


def _bool(value: bool = True, line: int = 0, column: int = 0) -> nodes.BoolLiteral:
    return nodes.BoolLiteral(value=value, line=line, column=column)


def _char(value: str = "a", line: int = 0, column: int = 0) -> nodes.CharLiteral:
    return nodes.CharLiteral(value=value, line=line, column=column)


def _binary(op: str, left: nodes.Expression, right: nodes.Expression) -> nodes.Binary:
    return nodes.Binary(op, left, right, OPERATOR_LINE, OPERATOR_COLUMN)


def _unary(op: str, operand: nodes.Expression) -> nodes.Unary:
    return nodes.Unary(op, operand, OPERATOR_LINE, OPERATOR_COLUMN)


def _convert(target: nodes.CliteType, operand: nodes.Expression) -> nodes.Convert:
    return nodes.Convert(target, operand, OPERATOR_LINE, OPERATOR_COLUMN)


def test_literals_type_when_checked() -> None:
    """Cada literal tem o tipo do seu valor (US1)."""
    checker = _checker_with()

    assert checker.check_expression(_int()) == "int"
    assert checker.check_expression(_float()) == "float"
    assert checker.check_expression(_bool()) == "bool"
    assert checker.check_expression(_char()) == "char"


def test_var_ref_type_when_variable_declared() -> None:
    """`VarRef` recebe o tipo da declaração registrada (US1)."""
    checker = _checker_with(nodes.VarDecl(name="x", type="float"))

    assert checker.check_expression(nodes.VarRef(name="x")) == "float"


def test_array_ref_type_when_array_declared() -> None:
    """`ArrayRef` com índice `int` recebe o tipo do array (US1)."""
    checker = _checker_with(nodes.ArrayDecl(name="v", type="char", size=ARRAY_SIZE))

    reference = nodes.ArrayRef(name="v", index=_int(FIRST_INDEX))

    assert checker.check_expression(reference) == "char"


def test_array_ref_index_when_float() -> None:
    """Índice não inteiro gera E3008 na posição do índice (US1)."""
    checker = _checker_with(nodes.ArrayDecl(name="v", type="int", size=ARRAY_SIZE))

    index = _float(1.0, line=INDEX_LINE, column=INDEX_COLUMN)
    result = checker.check_expression(nodes.ArrayRef(name="v", index=index))

    assert result is None
    assert [erro.code for erro in checker.errors] == ["E3008"]
    assert (checker.errors[0].line, checker.errors[0].column) == (INDEX_LINE, INDEX_COLUMN)


def test_array_ref_when_index_invalid() -> None:
    """Índice que falhou não anota o ArrayRef nem repete diagnóstico (US2, D-12)."""
    checker = _checker_with(nodes.ArrayDecl(name="v", type="int", size=ARRAY_SIZE))

    index = nodes.VarRef(name="y", line=INDEX_LINE, column=INDEX_COLUMN)
    reference = nodes.ArrayRef(name="v", index=index)

    assert checker.check_expression(reference) is None
    assert [erro.code for erro in checker.errors] == ["E3001"]
    assert reference not in checker.annotations


def test_var_ref_when_name_is_array() -> None:
    """Array usado sem índice gera E3009 na posição da referência (US1)."""
    checker = _checker_with(nodes.ArrayDecl(name="v", type="int", size=ARRAY_SIZE))

    reference = nodes.VarRef(name="v", line=REFERENCE_LINE, column=REFERENCE_COLUMN)

    assert checker.check_expression(reference) is None
    assert [erro.code for erro in checker.errors] == ["E3009"]
    assert (checker.errors[0].line, checker.errors[0].column) == (
        REFERENCE_LINE,
        REFERENCE_COLUMN,
    )


def test_array_ref_when_name_is_scalar() -> None:
    """Índice aplicado a variável simples gera E3009 (US1)."""
    checker = _checker_with(nodes.VarDecl(name="x", type="int"))

    reference = nodes.ArrayRef(name="x", index=_int())

    assert checker.check_expression(reference) is None
    assert [erro.code for erro in checker.errors] == ["E3009"]


def test_var_ref_when_undeclared() -> None:
    """Nome ausente propaga o E3001 da tabela de símbolos (US1, #12)."""
    checker = _checker_with()

    reference = nodes.VarRef(name="y", line=REFERENCE_LINE, column=REFERENCE_COLUMN)

    assert checker.check_expression(reference) is None
    assert [erro.code for erro in checker.errors] == ["E3001"]
    assert (checker.errors[0].line, checker.errors[0].column) == (
        REFERENCE_LINE,
        REFERENCE_COLUMN,
    )


def test_annotations_when_valid_expression() -> None:
    """Expressão válida e suas subexpressões ficam anotadas (FR-010)."""
    checker = _checker_with()
    expression = nodes.Binary("+", _int(LEFT_OPERAND), _int(RIGHT_OPERAND))

    assert checker.check_expression(expression) == "int"
    assert checker.annotations[expression] == "int"
    assert checker.annotations[expression.left] == "int"
    assert checker.annotations[expression.right] == "int"


def test_arithmetic_type_when_operands_share_type() -> None:
    """Aritmética homogênea devolve o próprio tipo do par (US2)."""
    checker = _checker_with()

    assert checker.check_expression(_binary("+", _int(LEFT_OPERAND), _int(RIGHT_OPERAND))) == "int"
    assert (
        checker.check_expression(_binary("*", _float(FLOAT_OPERAND), _float(LEFT_OPERAND)))
        == "float"
    )
    assert checker.errors == []


def test_arithmetic_when_types_mixed() -> None:
    """`1 + 2.0` gera E3004 na posição do operador (US2)."""
    checker = _checker_with()

    result = checker.check_expression(_binary("+", _int(LEFT_OPERAND), _float(FLOAT_OPERAND)))

    assert result is None
    assert [erro.code for erro in checker.errors] == ["E3004"]
    assert (checker.errors[0].line, checker.errors[0].column) == (
        OPERATOR_LINE,
        OPERATOR_COLUMN,
    )
    assert "mesmo tipo" in checker.errors[0].message


def test_arithmetic_when_bool_operand() -> None:
    """`true + 1` gera E3004 (US2)."""
    checker = _checker_with()

    assert checker.check_expression(_binary("+", _bool(), _int())) is None
    assert [erro.code for erro in checker.errors] == ["E3004"]


def test_modulo_when_int_operands() -> None:
    """`%` com inteiros produz int (US2)."""
    checker = _checker_with()

    assert checker.check_expression(_binary("%", _int(LEFT_OPERAND), _int(RIGHT_OPERAND))) == "int"


def test_modulo_when_float_operands() -> None:
    """`%` em float gera E3004 (US2)."""
    checker = _checker_with()

    assert (
        checker.check_expression(_binary("%", _float(FLOAT_OPERAND), _float(LEFT_OPERAND))) is None
    )
    assert [erro.code for erro in checker.errors] == ["E3004"]


def test_relational_type_when_operands_share_type() -> None:
    """Relacionais com o mesmo tipo produzem bool, inclusive char (US2)."""
    checker = _checker_with()

    assert checker.check_expression(_binary("<", _int(), _int(LEFT_OPERAND))) == "bool"
    assert checker.check_expression(_binary("<=", _char(), _char("b"))) == "bool"


def test_relational_when_types_mixed() -> None:
    """`1 < 2.0` gera E3004 (US2)."""
    checker = _checker_with()

    assert checker.check_expression(_binary("<", _int(), _float(FLOAT_OPERAND))) is None
    assert [erro.code for erro in checker.errors] == ["E3004"]


def test_logical_type_when_bool_operands() -> None:
    """`&&`/`||` com bool produzem bool (US2)."""
    checker = _checker_with()

    assert checker.check_expression(_binary("&&", _bool(), _bool(False))) == "bool"
    assert checker.check_expression(_binary("||", _bool(), _bool(False))) == "bool"


def test_logical_when_int_operand() -> None:
    """`1 && true` gera E3004 (US2)."""
    checker = _checker_with()

    assert checker.check_expression(_binary("&&", _int(), _bool())) is None
    assert [erro.code for erro in checker.errors] == ["E3004"]


def test_unary_when_valid() -> None:
    """`!bool` e `-numérico` preservam a regra de tipo (US2)."""
    checker = _checker_with()

    assert checker.check_expression(_unary("!", _bool())) == "bool"
    assert checker.check_expression(_unary("-", _int())) == "int"
    assert checker.check_expression(_unary("-", _float())) == "float"


def test_unary_when_invalid() -> None:
    """`!1` e `-true` geram E3006 na posição do operador (US2)."""
    checker = _checker_with()

    assert checker.check_expression(_unary("!", _int())) is None
    assert checker.check_expression(_unary("-", _bool())) is None

    assert [erro.code for erro in checker.errors] == ["E3006", "E3006"]
    assert (checker.errors[0].line, checker.errors[0].column) == (
        OPERATOR_LINE,
        OPERATOR_COLUMN,
    )


def test_errors_accumulated_when_independent() -> None:
    """Erros independentes na mesma árvore são todos registrados (US2, D-12)."""
    checker = _checker_with()
    left = _binary("+", _int(), _float(FLOAT_OPERAND))
    right = _binary("+", _bool(), _int())
    expression = _binary("*", left, right)

    assert checker.check_expression(expression) is None
    assert [erro.code for erro in checker.errors] == ["E3004", "E3004"]


def test_errors_not_cascaded_when_child_invalid() -> None:
    """Filho inválido não repete diagnóstico no pai (US2, D-12)."""
    checker = _checker_with()
    expression = _binary("*", _binary("+", _int(), _float(FLOAT_OPERAND)), _int())

    assert checker.check_expression(expression) is None
    assert [erro.code for erro in checker.errors] == ["E3004"]
    assert expression not in checker.annotations


def test_errors_and_annotations_when_mutated_are_copies() -> None:
    """Listas/mapas expostos são cópias defensivas (contrato C4)."""
    checker = _checker_with()
    checker.check_expression(_binary("+", _int(), _float(FLOAT_OPERAND)))
    annotated = len(checker.annotations)

    checker.errors.clear()
    checker.annotations.clear()

    assert annotated > 0
    assert len(checker.errors) == 1
    assert len(checker.annotations) == annotated


def test_conversion_type_when_operand_accepted() -> None:
    """`int(float|char)`, `float(int)` e `char(int)` produzem o alvo (US3)."""
    checker = _checker_with()

    assert checker.check_expression(_convert("int", _float(FLOAT_OPERAND))) == "int"
    assert checker.check_expression(_convert("int", _char())) == "int"
    assert checker.check_expression(_convert("float", _int())) == "float"
    assert checker.check_expression(_convert("char", _int())) == "char"
    assert checker.errors == []


def test_conversion_bool_when_any_operand() -> None:
    """`bool(1)` gera E3007 na posição da conversão (US3, D-07)."""
    checker = _checker_with()

    result = checker.check_expression(_convert("bool", _int()))

    assert result is None
    assert [erro.code for erro in checker.errors] == ["E3007"]
    assert (checker.errors[0].line, checker.errors[0].column) == (
        OPERATOR_LINE,
        OPERATOR_COLUMN,
    )


def test_conversion_when_operand_type_not_accepted() -> None:
    """Conversão de tipo não aceito gera E3006 (US3, Q1)."""
    checker = _checker_with()
    invalid = [
        _convert("int", _bool()),
        _convert("char", _float(FLOAT_OPERAND)),
        _convert("int", _int()),
        _convert("float", _float()),
    ]

    for expression in invalid:
        assert checker.check_expression(expression) is None

    assert [erro.code for erro in checker.errors] == ["E3006"] * len(invalid)


def test_conversion_nested_when_inner_invalid() -> None:
    """Conversão de conversão inválida não repete diagnóstico (US3, D-12)."""
    checker = _checker_with()
    inner = _convert("float", _bool())
    outer = _convert("int", inner)

    assert checker.check_expression(outer) is None
    assert [erro.code for erro in checker.errors] == ["E3006"]
    assert outer not in checker.annotations
    assert inner not in checker.annotations
