"""Casos observáveis do despacho dinâmico (ticket 031)."""

import pytest

from clite.errors import RuntimeCliteError
from clite.interpreter.evaluator import Evaluator
from clite.parser.parser import Parser
from clite.values import IntValue

OVERRIDE_RESULT = 2
INHERITED_RESULT = 3
UPCAST_RESULT = 6


def run(source: str):
    return Evaluator().run(Parser(source).parse_program())


def test_override_is_selected_by_dynamic_class() -> None:
    state = run("""class Base { int value() { return 1; } }
        class Child extends Base { int value() { return 2; } }
        int main() { Base item; int result; item = new Child(); result = item.value(); }""")
    assert state.get("result") == IntValue(OVERRIDE_RESULT)


def test_inherited_method_is_found_when_subclass_does_not_override() -> None:
    state = run("""class Base { int value() { return 3; } }
        class Child extends Base { }
        int main() { Child item; int result; item = new Child(); result = item.value(); }""")
    assert state.get("result") == IntValue(INHERITED_RESULT)


def test_upcast_preserves_dynamic_object_for_later_dispatch() -> None:
    state = run("""class Root { int value() { return 4; } }
        class Middle extends Root { int value() { return 5; } }
        class Leaf extends Middle { int value() { return 6; } }
        int main() { Root item; int result; item = new Leaf(); result = item.value(); }""")
    assert state.get("result") == IntValue(UPCAST_RESULT)


def test_method_call_on_undefined_object_raises_e4101() -> None:
    with pytest.raises(RuntimeCliteError) as error:
        run("class Base { int value() { return 1; } } int main() { Base item; item.value(); }")
    assert error.value.code == "E4101"
