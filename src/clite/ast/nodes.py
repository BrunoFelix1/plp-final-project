"""Nós da AST de CLite (docs/01 §6; Apêndice A.2 e A.5.2).

Dados puros e imutáveis (D-02): a AST carrega apenas a estrutura essencial
para as fases seguintes; checagem de tipos e avaliação ficam nos visitantes
``clite.semantic`` e ``clite.interpreter``. Pontuação e parênteses não viram
nó (Tucker e Noonan §2.5.1): só o que a semântica consome sobe para a árvore.

Todo nó carrega ``line``/``column`` (1-based) para os relatórios de erro; o
padrão ``0`` significa "não informado", permitindo construir árvores sem
posição (ex.: testes e construção programática).

Sequências de nós (``Block.commands``, ``Program.declarations`` e
``Program.commands``) são ``tuple``: com ``list`` o nó seria só raso-imutável
(``append`` por fora alteraria a árvore) e não seria hasheável.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

# Tipos primitivos declaráveis na v1 (docs/01 §6); a restrição é estática.
CliteType = Literal["int", "float", "char", "bool"]
TypeName = str
ReturnType = CliteType | Literal["void"] | str


@dataclass(frozen=True)
class IntLiteral:
    """Valor inteiro literal, ex.: ``42``."""

    value: int
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class FloatLiteral:
    """Valor de ponto flutuante literal, ex.: ``3.14``."""

    value: float
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class BoolLiteral:
    """Valor booleano literal: ``true`` ou ``false``."""

    value: bool
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class CharLiteral:
    """Valor caractere literal, ex.: ``'a'`` (um caractere imprimível)."""

    value: str
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class VarRef:
    """Referência a variável simples, ex.: ``x``."""

    name: str
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class ArrayRef:
    """Referência a elemento de array, ex.: ``v[i]``."""

    name: str
    index: Expression
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Binary:
    """Operação binária: operador + dois operandos da mesma categoria."""

    op: str
    left: Expression
    right: Expression
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Unary:
    """Operação unária prefixa: ``-`` ou ``!`` aplicado a um termo."""

    op: str
    operand: Expression
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Convert:
    """Conversão explícita ``Tipo ( Expressão )``; a validação é semântica."""

    target_type: CliteType
    operand: Expression
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class VarDecl:
    """Declaração de variável simples, ex.: ``int x;``."""

    name: str
    type: TypeName
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class ArrayDecl:
    """Declaração de array de tamanho fixo; o tamanho é literal inteiro."""

    name: str
    type: CliteType
    size: int
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Skip:
    """Comando vazio ``;``: presente como estrutura, sem efeito."""

    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Parameter:
    name: str
    type: TypeName
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class FieldDecl:
    name: str
    type: CliteType
    size: int | None = None
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class MethodDecl:
    name: str
    return_type: ReturnType
    parameters: tuple[Parameter, ...]
    declarations: tuple[Declaration, ...]
    commands: tuple[Command, ...]
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class ConstructorDecl:
    """Construtor explícito; não possui tipo de retorno nem despacho dinâmico."""

    name: str
    parameters: tuple[Parameter, ...]
    declarations: tuple[Declaration, ...]
    commands: tuple[Command, ...]
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class ClassDecl:
    name: str
    extends: str | None
    members: tuple[FieldDecl | MethodDecl | ConstructorDecl, ...]
    line: int = 0
    column: int = 0


# ================================================= #
# Ticket 017 - Instrucao Print
# ================================================= #
# Print --> Representa um comando de impressao na AST.
# ================================================= #
# expression --> Expressao cujo valor sera exibido.
# line --> Linha onde o comando aparece no codigo.
# column --> Coluna onde o comando aparece no codigo.
# ================================================= #
# frozen=True --> Impede alterar os atributos do no
# depois que ele for criado.
# ================================================= #
# A classe apenas representa a instrucao.
# A execucao sera responsabilidade do Evaluator.
# ================================================= #
# A classe Print não realiza a impressão. Ela apenas representa a instrução na árvore sintática abstrata.
# ================================================= #
@dataclass(frozen=True)
class Print:
    """Instrucao de impressao: print(expressao);"""

    expression: Expression
    line: int = 0
    column: int = 0


# ================================================= #
# Ticket 017 - Print em contexto de expressao
#
# DECISAO ARQUITETURAL:
# Print e uma instrucao, nao uma expressao CLite.
#
# PrintExpression representa exclusivamente o uso
# invalido de print em um contexto de expressao.
#
# O parser constroi este no para permitir que o
# checker produza o erro semantico exigido pela #017.
#
# O no nao torna print uma expressao valida.
# ================================================= #


@dataclass(frozen=True)
class PrintExpression:
    """Uso invalido de print como expressao, rejeitado pelo checker."""

    expression: Expression
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class ThisRef:
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class NewObject:
    class_name: str
    arguments: tuple[Expression, ...] = ()
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class MemberAccess:
    receiver: Expression
    name: str
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class MethodCall:
    name: str
    arguments: tuple[Expression, ...]
    receiver: Expression | None = None
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Return:
    expression: Expression | None = None
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Call:
    call: MethodCall
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Block:
    """Sequência de comandos; não cria escopo (D-06)."""

    commands: tuple[Command, ...]
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Assign:
    """Atribuição: alvo é variável simples ou elemento de array."""

    target: VarRef | ArrayRef | MemberAccess
    source: Expression
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class If:
    """Condicional; o ramo ``else`` é opcional (docs/01 §6, ``senão?``)."""

    test: Expression
    then: Command
    else_branch: Command | None = None
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class While:
    """Laço com teste no início: repete ``body`` enquanto ``test``."""

    test: Expression
    body: Command
    line: int = 0
    column: int = 0


@dataclass(frozen=True)
class Program:
    """Programa completo: declarações seguidas dos comandos de ``main``."""

    declarations: tuple[Declaration, ...]
    commands: tuple[Command, ...]
    line: int = 0
    column: int = 0
    classes: tuple[ClassDecl, ...] = ()


# Aliases de união: só tipos, sem lógica (D-02). Consumidores recebem uniões
# fechadas, o que permite despacho exaustivo nos visitantes futuros.
# ================================================= #
# Ticket 017 - Atualizacao dos comandos da AST
# ADD Print .
# Command --> Define os nos aceitos como comandos.
# Print --> Passa a ser reconhecido como uma instrucao.
# Print nao pertence a Expression, porque imprimir, um valor e uma instrucao, nao uma expressao.
# -->  Essa alteração serve para que o checker consiga receber a construção inválida como parte da AST.
# ================================================= #
Declaration = VarDecl | ArrayDecl
Command = Skip | Block | Assign | If | While | Print | Return | Call

Expression = (
    VarRef
    | ArrayRef
    | Binary
    | Unary
    | Convert
    | IntLiteral
    | FloatLiteral
    | BoolLiteral
    | CharLiteral
    | PrintExpression
    | ThisRef
    | NewObject
    | MemberAccess
    | MethodCall
)
