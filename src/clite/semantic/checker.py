"""Checagem de tipos de expressões (ticket 013; Tucker e Noonan §6.1/§6.3).

Cada operador impõe uma restrição aos operandos e fixa o tipo do resultado
(regras A.5-A.6, Apêndice A.3); conversões explícitas convertem. O checker não
executa nada: percorre a AST, acumula diagnósticos (D-12) e anota cada expressão
válida com seu tipo estático, sem mutar os nós (D-02, D-16).

A anotação é um mapa ``expressão → tipo``: o tipo é função da estrutura e da
tabela de símbolos, então duas expressões estruturalmente iguais têm o mesmo
tipo e podem compartilhar a chave sem ambiguidade.
"""

from __future__ import annotations

from typing import cast

from clite.ast import nodes
from clite.errors import SemanticError
from clite.symbols import ClassTable, SymbolTable

CliteType = nodes.CliteType

# Códigos E3xxx desta fatia (docs/06 §3; formato em docs/03 §5).
ERROR_CODE_ASSIGNMENT_TYPE = "E3003"
ERROR_CODE_OPERAND_TYPE = "E3004"
ERROR_CODE_CONDITION_TYPE = "E3005"
ERROR_CODE_OPERATOR_TYPE = "E3006"
ERROR_CODE_BOOLEAN_CONVERSION = "E3007"
ERROR_CODE_ARRAY_INDEX_TYPE = "E3008"
ERROR_CODE_ARRAY_MISUSE = "E3009"
# ================================================= #
# Ticket 017 - Print utilizado como expressao
#
# E3010 --> Erro semantico quando print e utilizado
# em um contexto que exige uma expressao.
#
# DECISAO ARQUITETURAL:
# Print permanece uma instrucao da linguagem CLite.
# PrintExpression existe somente para permitir que
# o checker identifique esse uso invalido.
# ================================================= #

ERROR_CODE_PRINT_EXPRESSION = "E3010"

# Operadores agrupados pela regra de tipo (docs/01 §7).
ARITHMETIC_OPERATORS = frozenset({"+", "-", "*", "/"})
INTEGER_OPERATORS = frozenset({"%"})
RELATIONAL_OPERATORS = frozenset({"<", "<=", ">", ">=", "==", "!="})
LOGICAL_OPERATORS = frozenset({"&&", "||"})
NEGATION_OPERATOR = "!"
ARITHMETIC_NEGATION_OPERATOR = "-"

NUMERIC_TYPES: frozenset[CliteType] = frozenset({"int", "float"})
INDEX_TYPE: CliteType = "int"

# Operandos aceitos por cada conversão (docs/01 §7.6); `bool` não converte (D-07).
CONVERSIONS: dict[CliteType, frozenset[CliteType]] = {
    "int": frozenset({"float", "char"}),
    "float": frozenset({"int"}),
    "char": frozenset({"int"}),
    "bool": frozenset(),
}

# Regra A.4.2: origens aceitas por cada tipo de destino.
ASSIGNABLE_TYPES: dict[CliteType, frozenset[CliteType]] = {
    "float": frozenset({"float", "int"}),
    "int": frozenset({"int", "char"}),
    "bool": frozenset({"bool"}),
    "char": frozenset({"char"}),
}


class TypeChecker:
    """Visitante de expressões: devolve o tipo e acumula diagnósticos (D-12)."""

    def __init__(self, symbols: SymbolTable) -> None:
        self._symbols = symbols
        self._annotations: dict[nodes.Expression, CliteType] = {}
        self._errors: list[SemanticError] = []

    @property
    def annotations(self) -> dict[nodes.Expression, CliteType]:
        """Cópia defensiva do mapa expressão → tipo (contrato C4)."""
        return dict(self._annotations)

    @property
    def errors(self) -> list[SemanticError]:
        """Cópia defensiva dos diagnósticos acumulados (contrato C4)."""
        return list(self._errors)

    def check_expression(self, expression: nodes.Expression) -> CliteType | None:
        """Devolve o tipo estático; ``None`` quando a expressão (ou filho) falhou."""
        static_type = self._type_of(expression)
        if static_type is not None:
            self._annotations[expression] = static_type
        return static_type

    def _type_of(self, expression: nodes.Expression) -> CliteType | None:
        match expression:
            case nodes.IntLiteral():
                return "int"
            case nodes.FloatLiteral():
                return "float"
            case nodes.BoolLiteral():
                return "bool"
            case nodes.CharLiteral():
                return "char"
            case nodes.VarRef():
                return self._check_var_ref(expression)
            case nodes.ArrayRef():
                return self._check_array_ref(expression)
            case nodes.Binary():
                return self._check_binary(expression)
            case nodes.Unary():
                return self._check_unary(expression)
            case nodes.Convert():
                return self._check_convert(expression)
            # ================================================= #
            # Ticket 017 - Validacao de PrintExpression
            #
            # PrintExpression --> Representa o uso invalido
            # de print como expressao.
            #
            # check_expression() --> Verifica a expressao
            # interna e registra seus possiveis erros.
            #
            # _fail() --> Registra o diagnostico E3010.
            #
            # O checker devolve None porque print nao
            # possui um tipo de retorno utilizavel.
            # ================================================= #
            case nodes.PrintExpression():
                self.check_expression(expression.expression)

                return self._fail(
                    expression,
                    ERROR_CODE_PRINT_EXPRESSION,
                    "print é uma instrução e não pode ser usado como expressão",
                )

        return None

    def _check_var_ref(self, reference: nodes.VarRef) -> CliteType | None:
        declaration = self._resolve(reference)
        if declaration is None:
            return None
        if isinstance(declaration, nodes.ArrayDecl):
            return self._fail(
                reference,
                ERROR_CODE_ARRAY_MISUSE,
                f"array '{reference.name}' exige índice",
            )
        return cast(CliteType, declaration.type)

    def _check_array_ref(self, reference: nodes.ArrayRef) -> CliteType | None:
        declaration = self._resolve(reference)
        if declaration is None:
            return None
        if not isinstance(declaration, nodes.ArrayDecl):
            return self._fail(
                reference,
                ERROR_CODE_ARRAY_MISUSE,
                f"variável '{reference.name}' não é array",
            )
        index_type = self.check_expression(reference.index)
        if index_type is None:
            return None
        if index_type != INDEX_TYPE:
            return self._fail(
                reference.index,
                ERROR_CODE_ARRAY_INDEX_TYPE,
                f"índice de array deve ser int, encontrado {index_type}",
            )
        return declaration.type

    def _resolve(self, reference: nodes.VarRef | nodes.ArrayRef) -> nodes.Declaration | None:
        """Busca a declaração; o E3001 da tabela entra na lista (D-12)."""
        try:
            return self._symbols.lookup(reference.name, reference.line, reference.column)
        except SemanticError as error:
            self._errors.append(error)
            return None

    def _check_binary(self, binary: nodes.Binary) -> CliteType | None:
        left = self.check_expression(binary.left)
        right = self.check_expression(binary.right)
        if left is None or right is None:
            return None
        if binary.op in ARITHMETIC_OPERATORS:
            return self._check_arithmetic(binary, left, right)
        if binary.op in INTEGER_OPERATORS:
            return self._check_integer_operator(binary, left, right)
        if binary.op in RELATIONAL_OPERATORS:
            return self._check_relational(binary, left, right)
        if binary.op in LOGICAL_OPERATORS:
            return self._check_logical(binary, left, right)
        return self._fail(binary, ERROR_CODE_OPERAND_TYPE, f"operador '{binary.op}' desconhecido")

    def _check_arithmetic(
        self, binary: nodes.Binary, left: CliteType, right: CliteType
    ) -> CliteType | None:
        if left not in NUMERIC_TYPES or right not in NUMERIC_TYPES:
            return self._fail(
                binary,
                ERROR_CODE_OPERAND_TYPE,
                f"operador '{binary.op}' exige int ou float, encontrado {left} e {right}",
            )
        if left != right:
            return self._fail(
                binary,
                ERROR_CODE_OPERAND_TYPE,
                f"operador '{binary.op}' exige operandos do mesmo tipo ({left} e {right})",
            )
        return left

    def _check_integer_operator(
        self, binary: nodes.Binary, left: CliteType, right: CliteType
    ) -> CliteType | None:
        if left != "int" or right != "int":
            return self._fail(
                binary,
                ERROR_CODE_OPERAND_TYPE,
                f"operador '%' só aceita int, encontrado {left} e {right}",
            )
        return "int"

    def _check_relational(
        self, binary: nodes.Binary, left: CliteType, right: CliteType
    ) -> CliteType | None:
        if left != right:
            return self._fail(
                binary,
                ERROR_CODE_OPERAND_TYPE,
                f"operador '{binary.op}' exige operandos do mesmo tipo ({left} e {right})",
            )
        return "bool"

    def _check_logical(
        self, binary: nodes.Binary, left: CliteType, right: CliteType
    ) -> CliteType | None:
        if left != "bool" or right != "bool":
            return self._fail(
                binary,
                ERROR_CODE_OPERAND_TYPE,
                f"operador '{binary.op}' exige bool, encontrado {left} e {right}",
            )
        return "bool"

    def _check_unary(self, unary: nodes.Unary) -> CliteType | None:
        operand = self.check_expression(unary.operand)
        if operand is None:
            return None
        if unary.op == NEGATION_OPERATOR:
            if operand != "bool":
                return self._fail(
                    unary,
                    ERROR_CODE_OPERATOR_TYPE,
                    f"operador '!' exige bool, encontrado {operand}",
                )
            return "bool"
        if unary.op == ARITHMETIC_NEGATION_OPERATOR:
            if operand not in NUMERIC_TYPES:
                return self._fail(
                    unary,
                    ERROR_CODE_OPERATOR_TYPE,
                    f"operador '-' exige int ou float, encontrado {operand}",
                )
            return operand
        return self._fail(unary, ERROR_CODE_OPERATOR_TYPE, f"operador '{unary.op}' desconhecido")

    def _check_convert(self, convert: nodes.Convert) -> CliteType | None:
        operand = self.check_expression(convert.operand)
        if operand is None:
            return None
        if convert.target_type == "bool":
            return self._fail(
                convert,
                ERROR_CODE_BOOLEAN_CONVERSION,
                "conversão bool(...) não existe em CLite (D-07)",
            )
        if operand not in CONVERSIONS[convert.target_type]:
            return self._fail(
                convert,
                ERROR_CODE_OPERATOR_TYPE,
                f"conversão {convert.target_type}(...) não aceita operando do tipo {operand}",
            )
        return convert.target_type

    def _fail(self, node: nodes.Expression, code: str, message: str) -> CliteType | None:
        """Registra o diagnóstico na posição do nó infrator e devolve ``None``."""
        self._errors.append(SemanticError(node.line, node.column, message, code))
        return None


class ProgramChecker:
    """Verifica declarações e comandos do programa (regras A.3-A.4)."""

    def __init__(self) -> None:
        self._symbols = SymbolTable()
        self._classes = ClassTable()
        self._expressions = TypeChecker(self._symbols)
        self._errors: list[SemanticError] = []

    @property
    def annotations(self) -> dict[nodes.Expression, CliteType]:
        """Cópia defensiva das anotações de expressão coletadas (D-16)."""
        return self._expressions.annotations

    @property
    def errors(self) -> list[SemanticError]:
        """Cópia defensiva dos diagnósticos do programa e das expressões."""
        return list(self._errors)

    @property
    def classes(self) -> ClassTable:
        """Tabela OO coletada; expressões OO ainda não são verificadas."""
        return self._classes

    def check_program(self, program: nodes.Program) -> list[SemanticError]:
        """Registra declarações, percorre os comandos e devolve os diagnósticos."""
        try:
            self._classes.collect(program.classes)
        except SemanticError as error:
            self._errors.append(error)
        self._register_declarations(program.declarations)
        for command in program.commands:
            self._check_command(command)
        return self.errors

    def _register_declarations(self, declarations: tuple[nodes.Declaration, ...]) -> None:
        for declaration in declarations:
            try:
                self._symbols.declare(declaration)
            except SemanticError as error:
                self._errors.append(error)

    def _check_command(self, command: nodes.Command) -> None:
        match command:
            case nodes.Skip():
                return
            case nodes.Block():
                for child in command.commands:
                    self._check_command(child)
            case nodes.Assign():
                self._check_assign(command)
            case nodes.If():
                self._check_condition(command.test)
                self._check_command(command.then)
                if command.else_branch is not None:
                    self._check_command(command.else_branch)
            case nodes.While():
                self._check_condition(command.test)
                self._check_command(command.body)
            # ================================================= #
            # Ticket 017 - Verificacao semantica de Print
            #
            # nodes.Print() --> Identifica a instrucao print.
            # command.expression --> Expressao a ser impressa.
            # self._expression_type() --> Verifica o tipo da
            # expressao e registra possiveis erros semanticos.
            #
            # O checker nao executa nem imprime valores.
            # ================================================= #

            case nodes.Print():
                self._expression_type(command.expression)

            case _:
                return

    def _check_assign(self, assignment: nodes.Assign) -> None:
        target_type = self._expression_type(assignment.target)
        source_type = self._expression_type(assignment.source)
        if target_type is None or source_type is None:
            return
        if source_type not in ASSIGNABLE_TYPES[target_type]:
            self._errors.append(
                SemanticError(
                    assignment.line,
                    assignment.column,
                    f"não é possível atribuir {source_type} a {target_type}",
                    ERROR_CODE_ASSIGNMENT_TYPE,
                )
            )

    def _check_condition(self, test: nodes.Expression) -> None:
        test_type = self._expression_type(test)
        if test_type is None or test_type == "bool":
            return
        self._errors.append(
            SemanticError(
                test.line,
                test.column,
                f"condição deve ser bool, encontrado {test_type}",
                ERROR_CODE_CONDITION_TYPE,
            )
        )

    def _expression_type(self, expression: nodes.Expression) -> CliteType | None:
        """Checa a expressão e move os diagnósticos novos para o programa."""
        previous_errors = len(self._expressions.errors)
        static_type = self._expressions.check_expression(expression)
        self._errors.extend(self._expressions.errors[previous_errors:])
        return static_type


def check_program(program: nodes.Program) -> list[SemanticError]:
    """Atalho para checar um programa inteiro e devolver os diagnósticos."""
    return ProgramChecker().check_program(program)
