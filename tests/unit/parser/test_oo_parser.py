import pytest

from clite.ast.nodes import (
    Assign,
    ConstructorDecl,
    MemberAccess,
    MethodCall,
    MethodDecl,
    NewObject,
    Return,
)
from clite.errors import ParserError
from clite.parser.parser import Parser

CALL_COMMAND_INDEX = 2


def test_class_extends_fields_method_and_main() -> None:
    program = Parser("""
        class Animal { int legs; void speak() { print(0); } }
        class Dog extends Animal { int twice(int x) { return x * 2; } }
        int main() { Dog d; d = new Dog(); d.legs = 4; d.speak(); }
    """).parse_program()
    assert [item.name for item in program.classes] == ["Animal", "Dog"]
    assert isinstance(program.classes[1].members[0], MethodDecl)
    assert isinstance(program.commands[1], Assign)
    assert isinstance(program.commands[1].target, MemberAccess)
    assert isinstance(program.commands[CALL_COMMAND_INDEX].call, MethodCall)
    assert isinstance(program.commands[0].source, NewObject)


def test_return_without_value() -> None:
    program = Parser("class C { void f() { return; } } int main() {} ").parse_program()
    method = program.classes[0].members[0]
    assert isinstance(method, MethodDecl)
    assert isinstance(method.commands[0], Return)
    assert method.commands[0].expression is None


def test_constructor_with_parameters_and_new_arguments() -> None:
    program = Parser(
        "class C { C(int value) { int copy; copy = value; } } "
        "int main() { C c; c = new C(1); }"
    ).parse_program()

    constructor = program.classes[0].members[0]
    assert isinstance(constructor, ConstructorDecl)
    assert constructor.name == "C"
    assert [parameter.name for parameter in constructor.parameters] == ["value"]
    new_object = program.commands[0].source
    assert isinstance(new_object, NewObject)
    assert len(new_object.arguments) == 1


@pytest.mark.parametrize(
    "source",
    [
        "class C { void f( { } int main() {}",
        "int main() { x = new C(1; }",
    ],
)
def test_oo_syntax_errors_have_position(source: str) -> None:
    with pytest.raises(ParserError) as error:
        Parser(source).parse_program()
    assert error.value.code == "E2001"
    assert error.value.line > 0
    assert error.value.column > 0
