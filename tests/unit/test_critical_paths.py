"""Bordas críticas que não dependem da geração aleatória de exemplos."""

import pytest

from clite.ast import nodes
from clite.errors import LexicalError, RuntimeCliteError
from clite.interpreter.evaluator import Evaluator
from clite.lexer.lexer import tokenize
from clite.parser.parser import Parser
from clite.semantic.checker import TypeChecker
from clite.symbols import ClassTable, SymbolTable


@pytest.mark.parametrize("source", ["'", "'\n'"])
def test_literal_incompleto_ou_nao_imprimivel_tem_posicao(source: str) -> None:
    with pytest.raises(LexicalError) as error:
        tokenize(source)
    assert (error.value.code, error.value.line, error.value.column) == ("E1001", 1, 1)


@pytest.mark.parametrize(
    ("expression", "code"),
    [
        (nodes.Unary("-", nodes.VarRef("missing", 1, 1), 1, 1), "E3001"),
        (nodes.Unary("+", nodes.IntLiteral(1), 1, 1), "E3006"),
    ],
)
def test_api_do_checker_rejeita_unario_sem_tipo_ou_operador(
    expression: nodes.Unary, code: str
) -> None:
    checker = TypeChecker(SymbolTable())
    assert checker.check_expression(expression) is None
    assert [(error.code, error.line, error.column) for error in checker.errors] == [(code, 1, 1)]


def test_despacho_ausente_percorre_ate_a_raiz_sem_inventar_metodo() -> None:
    program = Parser("class A {} class B extends A {} int main() {}").parse_program()
    classes = ClassTable()
    classes.collect(program.classes)
    assert classes.dynamic_method("B", "missing") is None


def test_api_do_avaliador_rejeita_indice_invalido_se_checker_for_omitido() -> None:
    source = "int main() { int v[1]; print(v[0.0]); }"
    program = Parser(source).parse_program()
    with pytest.raises(RuntimeCliteError) as error:
        Evaluator().run(program)
    assert (error.value.code, error.value.line, error.value.column) == (
        "E9000",
        1,
        source.index("0.0") + 1,
    )
