"""Tabelas de símbolos de variáveis e classes (Apêndice A.3 e §6.3).

Escopo único (D-06): blocos não criam escopo; o mapa é plano, nome →
declaração, em ordem de inserção.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from types import MappingProxyType

from clite.ast import nodes
from clite.errors import SemanticError

# Códigos E3xxx desta fatia (docs/06 §3; formato em docs/03 §5).
ERROR_CODE_UNDECLARED = "E3001"
ERROR_CODE_DUPLICATE = "E3002"
ERROR_CODE_CLASS_DUPLICATE = "E3101"
ERROR_CODE_INHERITANCE_CYCLE = "E3102"
ERROR_CODE_FIELD_DUPLICATE = "E3103"
ERROR_CODE_METHOD_DUPLICATE = "E3104"
ERROR_CODE_OVERRIDE = "E3105"
ERROR_CODE_CONSTRUCTOR_DUPLICATE = "E3112"
ERROR_CODE_CONSTRUCTOR_NAME = "E3111"
ERROR_CODE_CONSTRUCTOR_RETURN = "E3114"


@dataclass(frozen=True)
class MethodInfo:
    """Assinatura de método; o corpo continua sendo responsabilidade de fases futuras."""

    name: str
    return_type: nodes.ReturnType
    parameter_types: tuple[nodes.TypeName, ...]
    declaration: nodes.MethodDecl


@dataclass(frozen=True)
class ConstructorInfo:
    """Assinatura do construtor; construtores não participam de override."""

    name: str
    parameter_types: tuple[nodes.TypeName, ...]
    declaration: nodes.ConstructorDecl


@dataclass(frozen=True)
class ClassInfo:
    """Descrição imutável de uma classe e de seus membros declarados."""

    name: str
    ancestor: str | None
    fields: Mapping[str, nodes.FieldDecl]
    methods: Mapping[str, MethodInfo]
    constructor: ConstructorInfo | None
    declaration: nodes.ClassDecl

    @property
    def superclass(self) -> str | None:
        """Nome alternativo explícito para o ancestral (vocabulário OO)."""
        return self.ancestor


def _readonly[T](values: dict[str, T]) -> Mapping[str, T]:
    return MappingProxyType(dict(values))


class ClassTable:
    """Índice de classes, com validação da hierarquia e dos membros locais."""

    def __init__(self) -> None:
        self._classes: dict[str, ClassInfo] = {}

    def collect(self, classes: tuple[nodes.ClassDecl, ...]) -> None:
        """Coleta classes e membros em duas etapas, permitindo ancestral posterior."""
        pending: dict[str, nodes.ClassDecl] = {}
        for declaration in classes:
            if declaration.name in self._classes or declaration.name in pending:
                raise SemanticError(
                    declaration.line,
                    declaration.column,
                    f"classe '{declaration.name}' já declarada",
                    ERROR_CODE_CLASS_DUPLICATE,
                )
            pending[declaration.name] = declaration

        for declaration in pending.values():
            fields: dict[str, nodes.FieldDecl] = {}
            methods: dict[str, MethodInfo] = {}
            constructor: ConstructorInfo | None = None
            for member in declaration.members:
                if isinstance(member, nodes.FieldDecl):
                    if member.name in methods:
                        raise SemanticError(
                            member.line,
                            member.column,
                            f"nome '{member.name}' colide com método",
                            ERROR_CODE_FIELD_DUPLICATE,
                        )
                    if member.name in fields:
                        raise SemanticError(
                            member.line,
                            member.column,
                            f"campo '{member.name}' já declarado na classe '{declaration.name}'",
                            ERROR_CODE_FIELD_DUPLICATE,
                        )
                    fields[member.name] = member
                elif isinstance(member, nodes.MethodDecl):
                    if member.name == declaration.name:
                        raise SemanticError(
                            member.line,
                            member.column,
                            "construtor não pode declarar tipo de retorno",
                            ERROR_CODE_CONSTRUCTOR_RETURN,
                        )
                    if member.name in fields:
                        raise SemanticError(
                            member.line,
                            member.column,
                            f"nome '{member.name}' colide com campo",
                            ERROR_CODE_METHOD_DUPLICATE,
                        )
                    if member.name in methods:
                        raise SemanticError(
                            member.line,
                            member.column,
                            f"método '{member.name}' já declarado na classe '{declaration.name}'",
                            ERROR_CODE_METHOD_DUPLICATE,
                        )
                    methods[member.name] = MethodInfo(
                        member.name,
                        member.return_type,
                        tuple(parameter.type for parameter in member.parameters),
                        member,
                    )
                else:
                    if member.name != declaration.name:
                        raise SemanticError(
                            member.line,
                            member.column,
                            f"construtor '{member.name}' deve ter o nome da classe",
                            ERROR_CODE_CONSTRUCTOR_NAME,
                        )
                    if constructor is not None:
                        raise SemanticError(
                            member.line,
                            member.column,
                            f"construtor '{member.name}' duplicado",
                            ERROR_CODE_CONSTRUCTOR_DUPLICATE,
                        )
                    constructor = ConstructorInfo(
                        member.name,
                        tuple(parameter.type for parameter in member.parameters),
                        member,
                    )
            self._classes[declaration.name] = ClassInfo(
                declaration.name,
                declaration.extends,
                _readonly(fields),
                _readonly(methods),
                constructor,
                declaration,
            )

        for name in pending:
            self._validate_ancestry(name, set())
            self._validate_field_visibility(name)

    def lookup(self, name: str, line: int = 0, column: int = 0) -> ClassInfo:
        """Resolve uma classe; ancestral ausente é reportado como relação inválida."""
        try:
            return self._classes[name]
        except KeyError as error:
            raise SemanticError(
                line, column, f"classe '{name}' não declarada", ERROR_CODE_INHERITANCE_CYCLE
            ) from error

    @property
    def classes(self) -> Mapping[str, ClassInfo]:
        """Mapa somente leitura das classes coletadas."""
        return MappingProxyType(dict(self._classes))

    def ancestors(self, name: str) -> tuple[ClassInfo, ...]:
        """Retorna ancestrais do mais próximo ao mais distante."""
        result: list[ClassInfo] = []
        current = self.lookup(name)
        while current.ancestor is not None:
            current = self.lookup(
                current.ancestor, current.declaration.line, current.declaration.column
            )
            result.append(current)
        return tuple(result)

    def inherited_fields(self, name: str) -> tuple[nodes.FieldDecl, ...]:
        """Lista os campos ancestrais em ordem de declaração (base para derivada)."""
        result: list[nodes.FieldDecl] = []
        for ancestor in reversed(self.ancestors(name)):
            result.extend(ancestor.fields.values())
        return tuple(result)

    def all_fields(self, name: str) -> tuple[nodes.FieldDecl, ...]:
        """Lista campos herdados e próprios, sem permitir ocultação."""
        return self.inherited_fields(name) + tuple(self.lookup(name).fields.values())

    def field(self, class_name: str, member: str) -> nodes.FieldDecl | None:
        """Resolve campo no tipo estático e em seus ancestrais."""
        info = self.lookup(class_name)
        if member in info.fields:
            return info.fields[member]
        for ancestor in self.ancestors(class_name):
            if member in ancestor.fields:
                return ancestor.fields[member]
        return None

    def method(self, class_name: str, member: str) -> MethodInfo | None:
        """Resolve método no tipo estático e em seus ancestrais."""
        info = self.lookup(class_name)
        if member in info.methods:
            return info.methods[member]
        for ancestor in self.ancestors(class_name):
            if member in ancestor.methods:
                return ancestor.methods[member]
        return None

    def dynamic_method(self, class_name: str, member: str) -> MethodInfo | None:
        """Resolve pelo tipo dinâmico: classe concreta antes dos ancestrais."""
        current = self.lookup(class_name)
        while True:
            method = current.methods.get(member)
            if method is not None:
                return method
            if current.ancestor is None:
                return None
            current = self.lookup(current.ancestor)

    def is_subtype(self, source: str, target: str) -> bool:
        """Retorna se `source` é `target` ou uma subclasse transitiva."""
        if source == target:
            return True
        if source not in self._classes or target not in self._classes:
            return False
        current = self._classes[source].ancestor
        while current is not None:
            if current == target:
                return True
            current = self._classes[current].ancestor
        return False

    def _validate_ancestry(self, name: str, visiting: set[str]) -> None:
        if name in visiting:
            info = self._classes[name]
            raise SemanticError(
                info.declaration.line,
                info.declaration.column,
                f"ciclo na herança de '{name}'",
                ERROR_CODE_INHERITANCE_CYCLE,
            )
        info = self._classes[name]
        if info.ancestor is None:
            return
        if info.ancestor not in self._classes:
            raise SemanticError(
                info.declaration.line,
                info.declaration.column,
                f"classe ancestral '{info.ancestor}' não declarada",
                ERROR_CODE_INHERITANCE_CYCLE,
            )
        self._validate_ancestry(info.ancestor, visiting | {name})

    def _validate_field_visibility(self, name: str) -> None:
        info = self._classes[name]
        inherited = {field.name for field in self.inherited_fields(name)}
        for field in info.fields.values():
            if field.name in inherited:
                raise SemanticError(
                    field.line,
                    field.column,
                    f"campo '{field.name}' esconde campo ancestral",
                    ERROR_CODE_FIELD_DUPLICATE,
                )


ClassSymbolTable = ClassTable


class SymbolTable:
    """Mapa plano nome → declaração, em escopo único (D-06)."""

    def __init__(self) -> None:
        self._declarations: dict[str, nodes.Declaration] = {}
        self._class_table = ClassTable()

    @property
    def class_table(self) -> ClassTable:
        """Tabela de classes associada à tabela geral do programa."""
        return self._class_table

    def collect_classes(self, classes: tuple[nodes.ClassDecl, ...]) -> None:
        """Atalho para coletar as classes do programa nesta tabela."""
        self._class_table.collect(classes)

    def lookup_class(self, name: str, line: int = 0, column: int = 0) -> ClassInfo:
        """Resolve uma classe registrada na tabela geral."""
        return self._class_table.lookup(name, line, column)

    def declare(self, declaration: nodes.Declaration) -> None:
        """Registra a declaração; segundo registro do mesmo nome gera E3002."""
        if declaration.name in self._declarations:
            raise SemanticError(
                declaration.line,
                declaration.column,
                f"nome '{declaration.name}' já declarado",
                ERROR_CODE_DUPLICATE,
            )
        self._declarations[declaration.name] = declaration

    def lookup(self, name: str, line: int = 0, column: int = 0) -> nodes.Declaration:
        """Devolve a declaração registrada; nome ausente gera E3001."""
        if name not in self._declarations:
            raise SemanticError(
                line,
                column,
                f"variável '{name}' não declarada",
                ERROR_CODE_UNDECLARED,
            )
        return self._declarations[name]

    @property
    def declarations(self) -> list[nodes.Declaration]:
        """Cópia defensiva, em ordem de inserção (contrato com o checker)."""
        return list(self._declarations.values())
