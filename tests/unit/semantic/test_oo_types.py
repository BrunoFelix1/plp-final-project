"""Regras de tipos OO do ticket 030."""

from clite.ast import nodes
from clite.semantic.checker import ProgramChecker


def method(
    name: str,
    result: str,
    parameters: tuple[nodes.Parameter, ...] = (),
    commands: tuple[nodes.Command, ...] = (),
) -> nodes.MethodDecl:
    return nodes.MethodDecl(name, result, parameters, (), commands)


def constructor(
    name: str,
    parameters: tuple[nodes.Parameter, ...] = (),
    commands: tuple[nodes.Command, ...] = (),
) -> nodes.ConstructorDecl:
    return nodes.ConstructorDecl(name, parameters, (), commands)


def klass(
    name: str,
    parent: str | None,
    *members: nodes.FieldDecl | nodes.MethodDecl | nodes.ConstructorDecl,
) -> nodes.ClassDecl:
    return nodes.ClassDecl(name, parent, tuple(members))


def check(program: nodes.Program) -> list[str]:
    return [error.code for error in ProgramChecker().check_program(program)]


def test_subtyping_new_and_member_access_are_accepted() -> None:
    classes = (klass("Animal", None, nodes.FieldDecl("age", "int")), klass("Dog", "Animal"))
    program = nodes.Program(
        (nodes.VarDecl("a", "Animal"), nodes.VarDecl("d", "Dog")),
        (
            nodes.Assign(nodes.VarRef("a"), nodes.NewObject("Dog")),
            nodes.Assign(nodes.MemberAccess(nodes.VarRef("a"), "age"), nodes.IntLiteral(1)),
        ),
        classes=classes,
    )
    assert check(program) == []


def test_unrelated_assignment_and_missing_member_are_rejected() -> None:
    classes = (klass("A", None), klass("B", None))
    program = nodes.Program(
        (nodes.VarDecl("a", "A"), nodes.VarDecl("b", "B")),
        (
            nodes.Assign(nodes.VarRef("a"), nodes.NewObject("B")),
            nodes.Print(nodes.MemberAccess(nodes.VarRef("a"), "missing")),
        ),
        classes=classes,
    )
    assert check(program) == ["E3108", "E3106"]


def test_override_and_call_arguments() -> None:
    parent = method("f", "int", (nodes.Parameter("x", "int"),), (nodes.Return(nodes.VarRef("x")),))
    child = method(
        "f", "float", (nodes.Parameter("x", "float"),), (nodes.Return(nodes.FloatLiteral(1.0)),)
    )
    classes = (klass("A", None, parent), klass("B", "A", child))
    assert "E3105" in check(nodes.Program((), (), classes=classes))


def test_this_outside_method_and_return_contract() -> None:
    classes = (klass("A", None, method("f", "int", commands=(nodes.Return(),))),)
    program = nodes.Program(
        (), (nodes.Print(nodes.ThisRef()), nodes.Return(nodes.IntLiteral(1))), classes=classes
    )
    codes = check(program)
    assert "E3109" in codes
    assert "E3110" in codes


def test_method_call_arity_is_checked() -> None:
    m = method("f", "void", (nodes.Parameter("x", "int"),), (nodes.Return(),))
    classes = (klass("A", None, m),)
    program = nodes.Program(
        (nodes.VarDecl("a", "A"),),
        (nodes.Call(nodes.MethodCall("f", (), nodes.VarRef("a"))),),
        classes=classes,
    )
    assert check(program) == ["E3107"]


def test_constructor_arguments_are_type_checked() -> None:
    classes = (klass("Point", None, constructor("Point", (nodes.Parameter("x", "int"),))),)
    program = nodes.Program(
        (nodes.VarDecl("p", "Point"),),
        (nodes.Assign(nodes.VarRef("p"), nodes.NewObject("Point", (nodes.BoolLiteral(True),))),),
        classes=classes,
    )

    assert check(program) == ["E3113"]


def test_constructor_return_and_super_constructor_are_rejected() -> None:
    parent = klass("Base", None, constructor("Base", (nodes.Parameter("x", "int"),)))
    child = klass("Child", "Base", constructor("Child", commands=(nodes.Return(),)))

    assert check(nodes.Program((), (), classes=(parent, child))) == ["E3116", "E3114"]
