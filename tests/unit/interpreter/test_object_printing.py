"""A impressão de objetos observa valores e termina mesmo em grafos cíclicos."""

import pytest

from clite.interpreter.evaluator import Evaluator
from clite.parser.parser import Parser
from clite.semantic.checker import check_program


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ("class C {} int main() { print(new C()); }", "C{}\n"),
        ("class C { int n; } int main() { print(new C()); }", "C{ n=undef }\n"),
        (
            "class A { int a; } class C extends A { bool b; } "
            "int main() { C c; c = new C(); c.a = 7; c.b = true; print(c); }",
            "C{ a=7, b=true }\n",
        ),
        (
            "class C { C next; C() { next = this; } } int main() { print(new C()); }",
            "C{ next=C{...} }\n",
        ),
        (
            "class C { C next; } int main() { C a,b; a = new C(); b = new C(); "
            "a.next = b; b.next = a; print(a); }",
            "C{ next=C{ next=C{...} } }\n",
        ),
        (
            "class C { int v[2]; C() { v[0] = 7; } } int main() { print(new C()); }",
            "C{ v=[7, undef] }\n",
        ),
        (
            "class Leaf {} class C { Leaf a,b; } int main() { C c; c = new C(); "
            "c.a = new Leaf(); c.b = c.a; print(c); }",
            "C{ a=Leaf{}, b=Leaf{} }\n",
        ),
        ("int main() { print(1); print(2.0); print(true); print('A'); }", "1\n2.0\ntrue\nA\n"),
    ],
)
def test_impressao_representa_objeto_sem_endereco_ou_traceback(
    source: str, expected: str, capsys: pytest.CaptureFixture[str]
) -> None:
    program = Parser(source).parse_program()
    assert check_program(program) == []
    Evaluator().run(program)
    captured = capsys.readouterr()
    assert captured.out == expected
    assert captured.err == ""
