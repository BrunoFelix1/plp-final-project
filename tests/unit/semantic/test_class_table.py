"""Tabela de classes: herança, membros e assinaturas (ticket 028)."""

import pytest

from clite.ast import nodes
from clite.errors import SemanticError
from clite.symbols import ClassTable


def field(name: str, type_name: str = "int") -> nodes.FieldDecl:
    return nodes.FieldDecl(name, type_name)  # type: ignore[arg-type]


def method(name: str, return_type: str = "void") -> nodes.MethodDecl:
    return nodes.MethodDecl(name, return_type, (), (), ())  # type: ignore[arg-type]


def constructor(name: str, *parameters: nodes.Parameter) -> nodes.ConstructorDecl:
    return nodes.ConstructorDecl(name, tuple(parameters), (), ())


def klass(
    name: str,
    parent: str | None = None,
    *members: nodes.FieldDecl | nodes.MethodDecl | nodes.ConstructorDecl,
) -> nodes.ClassDecl:
    return nodes.ClassDecl(name, parent, tuple(members))


def test_collect_exposes_method_signature_and_inherited_fields() -> None:
    table = ClassTable()
    table.collect(
        (
            klass("Animal", None, field("legs"), method("speak")),
            klass("Dog", "Animal", method("run", "int")),
        )
    )

    dog = table.lookup("Dog")
    assert dog.ancestor == "Animal"
    assert dog.methods["run"].return_type == "int"
    assert dog.methods["run"].parameter_types == ()
    assert [item.name for item in table.inherited_fields("Dog")] == ["legs"]


def test_duplicate_class_is_e3101() -> None:
    table = ClassTable()
    table.collect((klass("A"),))
    with pytest.raises(SemanticError, match="E3101"):
        table.collect((klass("A"),))


def test_cycle_is_e3102() -> None:
    with pytest.raises(SemanticError, match="E3102"):
        ClassTable().collect((klass("A", "B"), klass("B", "A")))


def test_duplicate_or_hidden_field_is_e3103() -> None:
    with pytest.raises(SemanticError, match="E3103"):
        ClassTable().collect((klass("A", None, field("x"), field("x")),))
    with pytest.raises(SemanticError, match="E3103"):
        ClassTable().collect((klass("A", None, field("x")), klass("B", "A", field("x"))))


def test_duplicate_method_is_e3104() -> None:
    with pytest.raises(SemanticError, match="E3104"):
        ClassTable().collect((klass("A", None, method("m"), method("m")),))


def test_collects_constructor_signature() -> None:
    info = ClassTable()
    info.collect((klass("Point", None, constructor("Point", nodes.Parameter("x", "int"))),))

    point = info.lookup("Point")
    assert point.constructor is not None
    assert point.constructor.name == "Point"
    assert point.constructor.parameter_types == ("int",)


def test_rejects_constructor_with_wrong_name() -> None:
    with pytest.raises(SemanticError, match="E3111"):
        ClassTable().collect((klass("Point", None, constructor("Other")),))


def test_rejects_duplicate_constructor() -> None:
    with pytest.raises(SemanticError, match="E3112"):
        ClassTable().collect((klass("Point", None, constructor("Point"), constructor("Point")),))
