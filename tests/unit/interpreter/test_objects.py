"""Execução do modelo de objetos do ticket 029."""

import pytest

from clite.errors import RuntimeCliteError
from clite.interpreter.evaluator import Evaluator
from clite.parser.parser import Parser
from clite.values import IntValue, ObjectValue, Undef

FIELD_VALUE = 7
ALIAS_VALUE = 9
RETURN_VALUE = 5
SUPER_CONSTRUCTOR_VALUE = 4


def run(source: str):
    return Evaluator().run(Parser(source).parse_program())


def test_new_initializes_own_and_inherited_fields_and_this_mutates_field() -> None:
    state = run(
        """class Base { int inherited; }
        class Child extends Base { int own;
          int set(int value) { this.own = value; return this.own; }
        }
        int main() { Child c; int result; c = new Child(); result = c.set(7); }"""
    )
    obj = state.get("c")
    assert isinstance(obj, ObjectValue)
    assert obj.fields["inherited"] == Undef("int")
    assert obj.fields["own"] == IntValue(FIELD_VALUE)
    assert state.get("result") == IntValue(FIELD_VALUE)


def test_new_executes_constructor_and_implicit_super_constructor() -> None:
    source = (
        "class Base { int inherited; Base() { this.inherited = "
        + str(SUPER_CONSTRUCTOR_VALUE)
        + "; } } class Child extends Base { int own; "
        "Child(int value) { this.own = value; } } "
        "int main() { Child c; c = new Child(7); }"
    )
    state = run(source)
    obj = state.get("c")
    assert isinstance(obj, ObjectValue)
    assert obj.fields["inherited"] == IntValue(SUPER_CONSTRUCTOR_VALUE)
    assert obj.fields["own"] == IntValue(FIELD_VALUE)


def test_objects_are_aliased_when_assigned() -> None:
    state = run(
        """class C { int value; }
        int main() { C first; C alias; first = new C(); alias = first; alias.value = 9; }"""
    )
    first = state.get("first")
    assert first is state.get("alias")
    assert isinstance(first, ObjectValue)
    assert first.fields["value"] == IntValue(ALIAS_VALUE)


def test_reading_undefined_field_raises_e4102() -> None:
    with pytest.raises(RuntimeCliteError) as error:
        run("class C { int value; } int main() { C c; c = new C(); print(c.value); }")
    assert error.value.code == "E4102"


def test_method_frame_keeps_locals_and_returns_expression() -> None:
    state = run(
        """class C { int value;
          int add(int amount) { int local; local = amount + 1; this.value = local; return this.value; }
        }
        int main() { C c; int answer; c = new C(); answer = c.add(4); }"""
    )
    assert state.get("answer") == IntValue(RETURN_VALUE)


def test_method_without_return_raises_e4103() -> None:
    with pytest.raises(RuntimeCliteError) as error:
        run(
            "class C { int method() { int x; x = 1; } } int main() { C c; c = new C(); c.method(); }"
        )
    assert error.value.code == "E4103"
