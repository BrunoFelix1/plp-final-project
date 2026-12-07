"""Escopos OO: parâmetros/locais e campos, sem acesso às variáveis de main."""

import pytest

from clite.interpreter.evaluator import Evaluator
from clite.parser.parser import Parser
from clite.semantic.checker import check_program
from clite.values import IntValue

EXPECTED_VALUE = 7


def test_metodo_nao_enxerga_variavel_de_main() -> None:
    source = (
        "class C { int f() { return secret; } } "
        "int main() { int secret; C c; secret = 7; c = new C(); print(c.f()); }"
    )
    errors = check_program(Parser(source).parse_program())
    missing = next(error for error in errors if error.code == "E3001")
    assert (missing.line, missing.column) == (1, source.index("secret") + 1)
    assert "secret" in missing.message


@pytest.mark.parametrize(
    "member",
    [
        "int f(int n, int n) { return n; }",
        "int f() { int n; int n; n = 1; return n; }",
        "int f(int n) { int n; return n; }",
        "int n; int f(int n) { return n; }",
        "int n; int f() { int n; n = 1; return n; }",
        "C(int n, int n) { }",
    ],
)
def test_rejeita_duplicidade_ou_ocultacao_no_escopo_oo(member: str) -> None:
    source = f"class C {{ {member} }} int main() {{ }}"
    errors = check_program(Parser(source).parse_program())
    duplicate = next(error for error in errors if error.code == "E3002")
    assert duplicate.line == 1
    assert duplicate.column > 0
    assert "n" in duplicate.message


def test_campos_implicitos_em_construtor_metodo_e_heranca() -> None:
    source = """class Base { int n; Base() { n = 1; } }
class C extends Base {
    C(int initial) { n = initial; }
    void set(int value) { n = value; }
    int get() { return n; }
}
int main() { C c; int result; c = new C(3); c.set(7); result = c.get(); }
"""
    program = Parser(source).parse_program()
    assert check_program(program) == []
    assert Evaluator().run(program).get("result") == IntValue(EXPECTED_VALUE)


def test_local_pode_repetir_nome_de_variavel_de_main_sem_modifica_la() -> None:
    source = (
        "class C { int f(int n) { return n; } } "
        "int main() { int n, result; C c; n = 1; c = new C(); result = c.f(7); }"
    )
    program = Parser(source).parse_program()
    assert check_program(program) == []
    state = Evaluator().run(program)
    assert state.get("n") == IntValue(1)
    assert state.get("result") == IntValue(EXPECTED_VALUE)
