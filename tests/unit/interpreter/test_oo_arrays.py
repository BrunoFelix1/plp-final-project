"""Arrays primitivos pertencem ao ambiente local ou ao objeto, nunca a main."""

import pytest

from clite.errors import ParserError, RuntimeCliteError
from clite.interpreter.evaluator import Evaluator
from clite.parser.parser import Parser
from clite.semantic.checker import check_program
from clite.values import IntValue

EXPECTED_VALUE = 7


@pytest.mark.parametrize(
    "classes",
    [
        "class C { int f() { int v[2]; v[0] = 7; return v[0]; } }",
        "class C { int v[2]; C() { v[0] = 7; } int f() { return v[0]; } }",
        "class Base { int v[2]; } class C extends Base { int f() { v[1] = 7; return v[1]; } }",
        "class C { int result; C() { int v[2]; v[0] = 7; result = v[0]; } int f() { return result; } }",
    ],
)
def test_array_resolve_ambiente_oo_correto(classes: str) -> None:
    program = Parser(
        classes + " int main() { C c; int result; c = new C(); result = c.f(); }"
    ).parse_program()
    assert check_program(program) == []
    assert Evaluator().run(program).get("result") == IntValue(EXPECTED_VALUE)


@pytest.mark.parametrize(
    ("expression", "code"), [("v[2]", "E4003"), ("v[-1]", "E4003"), ("v[0]", "E4001")]
)
def test_array_local_preserva_diagnosticos(expression: str, code: str) -> None:
    source = (
        "class C { int f() { int v[2]; return " + expression + "; } } "
        "int main() { C c; c = new C(); c.f(); }"
    )
    program = Parser(source).parse_program()
    assert check_program(program) == []
    with pytest.raises(RuntimeCliteError) as error:
        Evaluator().run(program)
    assert (error.value.code, error.value.line, error.value.column) == (
        code,
        1,
        source.rindex(expression) + 1,
    )


@pytest.mark.parametrize(
    "source",
    [
        "class C {} int main() { C v[2]; }",
        "class C { C v[2]; } int main() {}",
        "class C { void f() { C v[2]; } } int main() {}",
    ],
)
def test_array_de_objetos_permanece_fora_da_gramatica(source: str) -> None:
    with pytest.raises(ParserError) as error:
        Parser(source).parse_program()
    assert error.value.code == "E2001"
    assert error.value.line == 1
    assert error.value.column > 0
