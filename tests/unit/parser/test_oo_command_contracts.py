"""Chamadas com receptores compostos e restrições normativas dos construtores."""

import pytest

from clite.errors import ParserError
from clite.interpreter.evaluator import Evaluator
from clite.parser.parser import Parser
from clite.semantic.checker import check_program
from clite.values import IntValue

EXPECTED_VALUE = 7


@pytest.mark.parametrize("call", ["this.set(7);", "set(7);"])
def test_chamada_em_comando_aceita_this_e_receptor_implicito(call: str) -> None:
    source = (
        "class C { int n; void set(int value) { n = value; } "
        "void f() { " + call + " } } "
        "int main() { C c; int result; c = new C(); c.f(); result = c.n; }"
    )
    program = Parser(source).parse_program()
    assert check_program(program) == []
    assert Evaluator().run(program).get("result") == IntValue(EXPECTED_VALUE)


@pytest.mark.parametrize("call", ["box.child.set(7);", "(box.child).set(7);"])
def test_chamada_em_comando_aceita_cadeia_de_campos(call: str) -> None:
    source = (
        "class C { int n; void set(int value) { n = value; } } "
        "class Box { C child; } int main() { Box box; int result; "
        "box = new Box(); box.child = new C(); " + call + " result = box.child.n; }"
    )
    program = Parser(source).parse_program()
    assert check_program(program) == []
    assert Evaluator().run(program).get("result") == IntValue(EXPECTED_VALUE)


@pytest.mark.parametrize("expression", ["--1", "!!true", "!-1"])
def test_rejeita_unarios_consecutivos_sem_parenteses(expression: str) -> None:
    with pytest.raises(ParserError) as error:
        Parser("int main() { print(" + expression + "); }").parse_program()
    assert error.value.code == "E2001"
    assert error.value.line == 1
    assert error.value.column > 0


@pytest.mark.parametrize("expression", ["-(-1)", "!(!true)", "-int(2.5)"])
def test_unarios_com_parenteses_e_conversao_permanecem_validos(expression: str) -> None:
    assert check_program(Parser("int main() { print(" + expression + "); }").parse_program()) == []


@pytest.mark.parametrize("member", ["int C() { return 1; }", "void C() {}"])
def test_construtor_nao_pode_declarar_tipo_de_retorno(member: str) -> None:
    errors = check_program(Parser("class C { " + member + " } int main() {}").parse_program())
    assert [(error.code, error.line) for error in errors] == [("E3114", 1)]
    assert errors[0].column > 0


def test_chamada_de_construtor_fora_de_new_e_e3115() -> None:
    source = "class C { C() {} } int main() { C c; c = new C(); c.C(); }"
    errors = check_program(Parser(source).parse_program())
    assert [(error.code, error.line, error.column) for error in errors] == [
        ("E3115", 1, source.rindex("C();") + 1)
    ]


def test_resultado_de_chamada_nao_pode_ser_base_de_alvo() -> None:
    source = "class C {} int main() { C c; c = new C(); c.copy().n = 1; }"
    with pytest.raises(ParserError) as error:
        Parser(source).parse_program()
    assert error.value.code == "E2001"
