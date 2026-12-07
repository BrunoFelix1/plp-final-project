"""A chamada validada estaticamente deve preservar os tipos durante a execução."""

import pytest

from clite.interpreter.evaluator import Evaluator
from clite.parser.parser import Parser
from clite.semantic.checker import check_program
from clite.values import FloatValue, IntValue

FLOAT_RESULT = 3.0
CHAR_CODE_RESULT = 66


@pytest.mark.parametrize(
    ("classes", "call", "expected"),
    [
        ("class C { float f(float n) { return n + 1.0; } }", "c.f(2)", FloatValue(FLOAT_RESULT)),
        ("class C { float f() { return 2; } }", "c.f() + 1.0", FloatValue(FLOAT_RESULT)),
        ("class C { int f() { return 'A'; } }", "c.f() + 1", IntValue(CHAR_CODE_RESULT)),
        (
            "class C { float n; C(float value) { n = value + 1.0; } float f() { return n; } }",
            "c.f()",
            FloatValue(FLOAT_RESULT),
        ),
    ],
)
def test_argumentos_e_retornos_recebem_conversoes_atribuiveis(
    classes: str, call: str, expected: FloatValue | IntValue
) -> None:
    allocation = "new C(2)" if "C(float" in classes else "new C()"
    result_type = "float" if isinstance(expected, FloatValue) else "int"
    source = (
        classes + f" int main() {{ C c; {result_type} result; c = {allocation}; result = {call}; }}"
    )
    program = Parser(source).parse_program()
    assert check_program(program) == []
    assert Evaluator().run(program).get("result") == expected


@pytest.mark.parametrize(
    "source",
    [
        "int main() { Missing n; }",
        "class C { Missing n; } int main() {}",
        "class C { Missing f() { Missing n; return n; } } int main() {}",
        "class C { void f(Missing n) {} } int main() {}",
        "class C { C(Missing n) {} } int main() {}",
        "class C { void f() { Missing n; } } int main() {}",
        "int main() { print(new Missing()); }",
    ],
)
def test_classe_declarada_deve_existir(source: str) -> None:
    errors = check_program(Parser(source).parse_program())
    assert any(error.code == "E3117" for error in errors)
    assert all(error.line > 0 and error.column > 0 for error in errors)


@pytest.mark.parametrize("expression", ["c.f()", "c.f() == c.f()", "c.f() + 1"])
def test_void_nao_e_valor(expression: str) -> None:
    source = "class C { void f() {} } int main() { C c; c = new C(); print(" + expression + "); }"
    errors = check_program(Parser(source).parse_program())
    assert any(error.code == "E3118" for error in errors)
    assert all(error.line == 1 and error.column > 0 for error in errors)


def test_override_nao_permite_promocao_de_retorno_primitivo() -> None:
    source = (
        "class A { float f() { return 1.0; } } "
        "class B extends A { int f() { return 1; } } int main() {}"
    )
    errors = check_program(Parser(source).parse_program())
    assert [error.code for error in errors] == ["E3105"]


def test_return_vazio_encerra_main_normalmente() -> None:
    program = Parser("int main() { int n; n = 1; return; n = 2; }").parse_program()
    assert check_program(program) == []
    assert Evaluator().run(program).get("n") == IntValue(1)


def test_objetos_nao_sao_operandos_relacionais() -> None:
    source = "class C {} int main() { C a,b; a = new C(); b = new C(); print(a < b); }"
    errors = check_program(Parser(source).parse_program())
    assert [error.code for error in errors] == ["E3004"]


def test_void_como_comando_e_retorno_covarante_de_classe() -> None:
    source = (
        "class A { A copy() { return new A(); } void f() { return; } } "
        "class B extends A { B copy() { return new B(); } } "
        "int main() { A a; a = new B(); a.f(); a = a.copy(); }"
    )
    program = Parser(source).parse_program()
    assert check_program(program) == []
    assert Evaluator().run(program).get("a").class_name == "B"


@pytest.mark.parametrize("body", ["", "if (true) return 1;", "while (true) { return 1; }"])
def test_metodo_nao_void_precisa_retorno_em_todos_os_caminhos(body: str) -> None:
    source = "class C { int f() { " + body + " } } int main() {}"
    errors = check_program(Parser(source).parse_program())
    assert [(error.code, error.line, error.column) for error in errors] == [
        ("E3110", 1, source.index("f()") + 1)
    ]
