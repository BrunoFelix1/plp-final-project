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

from clite.ast import nodes
from clite.errors import SemanticError
from clite.symbols import ERROR_CODE_DUPLICATE, ERROR_CODE_UNDECLARED, ClassTable, SymbolTable

CliteType = str

# Códigos E3xxx desta fatia (docs/06 §3; formato em docs/03 §5).
ERROR_CODE_ASSIGNMENT_TYPE = "E3003"
ERROR_CODE_OPERAND_TYPE = "E3004"
ERROR_CODE_CONDITION_TYPE = "E3005"
ERROR_CODE_OPERATOR_TYPE = "E3006"
ERROR_CODE_BOOLEAN_CONVERSION = "E3007"
ERROR_CODE_ARRAY_INDEX_TYPE = "E3008"
ERROR_CODE_ARRAY_MISUSE = "E3009"
ERROR_CODE_OVERRIDE = "E3105"
ERROR_CODE_FIELD_ACCESS = "E3106"
ERROR_CODE_METHOD_CALL = "E3107"
ERROR_CODE_INCOMPATIBLE_CLASS = "E3108"
ERROR_CODE_THIS_CONTEXT = "E3109"
ERROR_CODE_RETURN = "E3110"
ERROR_CODE_CONSTRUCTOR_ARGUMENTS = "E3113"
ERROR_CODE_CONSTRUCTOR_RETURN = "E3114"
ERROR_CODE_CONSTRUCTOR_CALL = "E3115"
ERROR_CODE_SUPER_CONSTRUCTOR = "E3116"
ERROR_CODE_UNKNOWN_TYPE = "E3117"
ERROR_CODE_VOID_VALUE = "E3118"
ERROR_CODE_MISSING_RETURN = "E4103"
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

    def __init__(self, symbols: SymbolTable, classes: ClassTable | None = None) -> None:
        self._symbols = symbols
        self._classes = classes or symbols.class_table
        self._current_class: str | None = None
        self._current_method: nodes.MethodDecl | None = None
        self._current_constructor: nodes.ConstructorDecl | None = None
        self._locals: dict[str, nodes.Declaration] = {}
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

    def check_expression(
        self, expression: nodes.Expression, *, allow_void: bool = False
    ) -> CliteType | None:
        """Devolve o tipo estático; ``None`` quando a expressão (ou filho) falhou."""
        static_type = self._type_of(expression)
        if static_type == "void" and not allow_void:
            return self._fail(expression, ERROR_CODE_VOID_VALUE, "chamada void não produz valor")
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
            case nodes.ThisRef():
                if self._current_class is None:
                    return self._fail(
                        expression,
                        ERROR_CODE_THIS_CONTEXT,
                        "'this' só pode ser usado dentro de método",
                    )
                return self._current_class
            case nodes.NewObject():
                self._check_constructor_call(expression)
                return expression.class_name
            case nodes.MemberAccess():
                return self._check_member_access(expression)
            case nodes.MethodCall():
                return self._check_method_call(expression)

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
        return declaration.type

    def _is_assignable(self, source: str, target: str) -> bool:
        if source in ASSIGNABLE_TYPES.get(target, frozenset()):
            return True
        return self._classes.is_subtype(source, target)

    def _check_member_access(self, access: nodes.MemberAccess) -> CliteType | None:
        receiver = self.check_expression(access.receiver)
        if receiver is None:
            return None
        if receiver not in self._classes.classes:
            return self._fail(
                access, ERROR_CODE_FIELD_ACCESS, f"tipo '{receiver}' não possui campos"
            )
        field = self._classes.field(receiver, access.name)
        if field is None:
            return self._fail(
                access,
                ERROR_CODE_FIELD_ACCESS,
                f"campo '{access.name}' não existe no tipo '{receiver}'",
            )
        if field.size is not None:
            return self._fail(
                access, ERROR_CODE_ARRAY_MISUSE, "array de campo exige índice pelo nome simples"
            )
        return field.type

    def _check_method_call(self, call: nodes.MethodCall) -> CliteType | None:
        receiver_type: str | None
        if call.receiver is None:
            if self._current_class is None:
                return self._fail(
                    call, ERROR_CODE_METHOD_CALL, "chamada sem receptor fora de método"
                )
            receiver_type = self._current_class
        else:
            receiver_type = self.check_expression(call.receiver)
        if receiver_type is None:
            return None
        if receiver_type not in self._classes.classes:
            return self._fail(
                call, ERROR_CODE_METHOD_CALL, f"tipo '{receiver_type}' não possui métodos"
            )
        owners = (self._classes.lookup(receiver_type), *self._classes.ancestors(receiver_type))
        if any(call.name == owner.name for owner in owners):
            return self._fail(
                call, ERROR_CODE_CONSTRUCTOR_CALL, "construtor só pode ser chamado por new"
            )
        method = self._classes.method(receiver_type, call.name)
        if method is None:
            return self._fail(
                call,
                ERROR_CODE_METHOD_CALL,
                f"método '{call.name}' não existe no tipo '{receiver_type}'",
            )
        if len(call.arguments) != len(method.parameter_types):
            return self._fail(
                call,
                ERROR_CODE_METHOD_CALL,
                f"método '{call.name}' espera {len(method.parameter_types)} argumento(s)",
            )
        valid = True
        for argument, parameter in zip(call.arguments, method.parameter_types, strict=True):
            argument_type = self.check_expression(argument)
            if argument_type is not None and not self._is_assignable(argument_type, parameter):
                self._fail(
                    argument,
                    ERROR_CODE_METHOD_CALL,
                    f"argumento incompatível: {argument_type} não é atribuível a {parameter}",
                )
                valid = False
        return method.return_type if valid else None

    def _check_constructor_call(self, expression: nodes.NewObject) -> None:
        try:
            info = self._classes.lookup(expression.class_name, expression.line, expression.column)
        except SemanticError as error:
            self._errors.append(
                SemanticError(
                    error.line,
                    error.column,
                    error.message,
                    ERROR_CODE_UNKNOWN_TYPE,
                )
            )
            return
        constructor = info.constructor
        expected = () if constructor is None else constructor.parameter_types
        if len(expression.arguments) != len(expected):
            self._errors.append(
                SemanticError(
                    expression.line,
                    expression.column,
                    f"construtor de '{expression.class_name}' espera {len(expected)} argumento(s)",
                    ERROR_CODE_CONSTRUCTOR_ARGUMENTS,
                )
            )
            return
        for argument, parameter in zip(expression.arguments, expected, strict=True):
            argument_type = self.check_expression(argument)
            if argument_type is not None and not self._is_assignable(argument_type, parameter):
                self._errors.append(
                    SemanticError(
                        argument.line,
                        argument.column,
                        f"argumento incompatível: {argument_type} não é atribuível a {parameter}",
                        ERROR_CODE_CONSTRUCTOR_ARGUMENTS,
                    )
                )

    def check_method(self, class_name: str, method: nodes.MethodDecl) -> None:
        """Checa corpo de método no contexto de classe e assinatura."""
        old_class, old_method, old_locals = self._current_class, self._current_method, self._locals
        self._current_class, self._current_method = class_name, method
        self._register_parameters(method.parameters)
        self._register_local_declarations(method.declarations)
        for command in method.commands:
            self._check_method_command(command)
        has_return = any(self._contains_return(command) for command in method.commands)
        if method.return_type != "void" and not has_return:
            self._errors.append(
                SemanticError(
                    method.line,
                    method.column,
                    f"método '{method.name}' termina sem return",
                    ERROR_CODE_RETURN,
                )
            )
        self._current_class, self._current_method, self._locals = old_class, old_method, old_locals

    def check_constructor(self, class_name: str, constructor: nodes.ConstructorDecl) -> None:
        old_class = self._current_class
        old_method = self._current_method
        old_constructor = self._current_constructor
        old_locals = self._locals
        self._current_class = class_name
        self._current_method = None
        self._current_constructor = constructor
        self._register_parameters(constructor.parameters)
        self._register_local_declarations(constructor.declarations)
        for command in constructor.commands:
            self._check_method_command(command)
        self._current_class = old_class
        self._current_method = old_method
        self._current_constructor = old_constructor
        self._locals = old_locals

    def _register_local_declarations(self, declarations: tuple[nodes.Declaration, ...]) -> None:
        for declaration in declarations:
            field = (
                self._classes.field(self._current_class, declaration.name)
                if self._current_class
                else None
            )
            if declaration.name in self._locals or field is not None:
                self._errors.append(
                    SemanticError(
                        declaration.line,
                        declaration.column,
                        f"nome local '{declaration.name}' já declarado ou colide com campo",
                        ERROR_CODE_DUPLICATE,
                    )
                )
            else:
                self._locals[declaration.name] = declaration

    def _register_parameters(self, parameters: tuple[nodes.Parameter, ...]) -> None:
        self._locals = {}
        declarations = tuple(
            nodes.VarDecl(parameter.name, parameter.type, parameter.line, parameter.column)
            for parameter in parameters
        )
        self._register_local_declarations(declarations)

    def _contains_return(self, command: nodes.Command) -> bool:
        match command:
            case nodes.Return():
                return True
            case nodes.Block():
                return any(self._contains_return(child) for child in command.commands)
            case nodes.If():
                return (
                    self._contains_return(command.then)
                    and command.else_branch is not None
                    and self._contains_return(command.else_branch)
                )
            case nodes.While():
                return False
            case _:
                return False

    def _check_method_command(self, command: nodes.Command) -> None:
        match command:
            case nodes.Block():
                for child in command.commands:
                    self._check_method_command(child)
            case nodes.Assign():
                target = self.check_expression(command.target)
                source = self.check_expression(command.source)
                if (
                    target is not None
                    and source is not None
                    and not self._is_assignable(source, target)
                ):
                    self._errors.append(
                        SemanticError(
                            command.line,
                            command.column,
                            f"não é possível atribuir {source} a {target}",
                            ERROR_CODE_INCOMPATIBLE_CLASS,
                        )
                    )
            case nodes.If():
                self._check_method_condition(command.test)
                self._check_method_command(command.then)
                if command.else_branch is not None:
                    self._check_method_command(command.else_branch)
            case nodes.While():
                self._check_method_condition(command.test)
                self._check_method_command(command.body)
            case nodes.Print():
                self.check_expression(command.expression)
            case nodes.Call():
                self.check_expression(command.call, allow_void=True)
            case nodes.Return():
                self._check_method_return(command)

    def _check_method_condition(self, expression: nodes.Expression) -> None:
        result = self.check_expression(expression)
        if result is not None and result != "bool":
            self._errors.append(
                SemanticError(
                    expression.line,
                    expression.column,
                    f"condição deve ser bool, encontrado {result}",
                    ERROR_CODE_CONDITION_TYPE,
                )
            )

    def _check_method_return(self, statement: nodes.Return) -> None:
        if self._current_constructor is not None:
            self._errors.append(
                SemanticError(
                    statement.line,
                    statement.column,
                    "return não é permitido em construtor",
                    ERROR_CODE_CONSTRUCTOR_RETURN,
                )
            )
            return
        expected = self._current_method.return_type if self._current_method else "void"
        actual = (
            None if statement.expression is None else self.check_expression(statement.expression)
        )
        valid = (expected == "void" and statement.expression is None) or (
            expected != "void" and actual is not None
        )
        if valid and actual is not None and not self._is_assignable(actual, expected):
            valid = False
        if not valid:
            self._errors.append(
                SemanticError(
                    statement.line,
                    statement.column,
                    f"return incompatível com tipo {expected}",
                    ERROR_CODE_RETURN,
                )
            )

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
            if self._current_class is not None:
                if reference.name in self._locals:
                    return self._locals[reference.name]
                field = self._classes.field(self._current_class, reference.name)
                if field is not None:
                    if field.size is not None:
                        return nodes.ArrayDecl(
                            field.name, field.type, field.size, field.line, field.column
                        )
                    return nodes.VarDecl(field.name, field.type, field.line, field.column)
                raise SemanticError(
                    reference.line,
                    reference.column,
                    f"variável '{reference.name}' não declarada",
                    ERROR_CODE_UNDECLARED,
                )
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
        if left in self._classes.classes or right in self._classes.classes:
            return self._fail(
                binary, ERROR_CODE_OPERAND_TYPE, "operador relacional exige tipos primitivos"
            )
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
        self._expressions = TypeChecker(self._symbols, self._classes)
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
            # Uma tabela parcial pode conter ciclos: não percorra seus membros.
            self._register_declarations(program.declarations)
            return self.errors
        self._validate_overrides()
        self._validate_super_constructors()
        self._validate_declared_types(program)
        self._register_declarations(program.declarations)
        for command in program.commands:
            self._check_command(command)
        for class_name, info in self._classes.classes.items():
            for method in info.methods.values():
                previous = len(self._expressions.errors)
                self._expressions.check_method(class_name, method.declaration)
                self._errors.extend(self._expressions.errors[previous:])
            if info.constructor is not None:
                previous = len(self._expressions.errors)
                self._expressions.check_constructor(class_name, info.constructor.declaration)
                self._errors.extend(self._expressions.errors[previous:])
        return self.errors

    def _validate_super_constructors(self) -> None:
        for info in self._classes.classes.values():
            if info.ancestor is None:
                continue
            parent = self._classes.lookup(
                info.ancestor, info.declaration.line, info.declaration.column
            )
            if parent.constructor is not None and parent.constructor.parameter_types:
                self._errors.append(
                    SemanticError(
                        info.declaration.line,
                        info.declaration.column,
                        f"superclasse '{parent.name}' exige construtor sem parâmetros",
                        ERROR_CODE_SUPER_CONSTRUCTOR,
                    )
                )

    def _validate_overrides(self) -> None:
        for info in self._classes.classes.values():
            if info.ancestor is None:
                continue
            for name, method in info.methods.items():
                parent = self._classes.method(info.ancestor, name)
                if parent is None:
                    continue
                same_return = method.return_type == parent.return_type
                covariant = (
                    method.return_type in self._classes.classes
                    and parent.return_type in self._classes.classes
                    and self._classes.is_subtype(method.return_type, parent.return_type)
                )
                compatible = method.parameter_types == parent.parameter_types and (
                    same_return or covariant
                )
                if not compatible:
                    self._errors.append(
                        SemanticError(
                            method.declaration.line,
                            method.declaration.column,
                            f"sobreescrita incompatível de '{name}'",
                            ERROR_CODE_OVERRIDE,
                        )
                    )

    def _register_declarations(self, declarations: tuple[nodes.Declaration, ...]) -> None:
        for declaration in declarations:
            try:
                self._symbols.declare(declaration)
            except SemanticError as error:
                self._errors.append(error)

    def _validate_declared_types(self, program: nodes.Program) -> None:
        for declaration in program.declarations:
            self._validate_type_name(declaration.type, declaration.line, declaration.column)
        for info in self._classes.classes.values():
            for field in info.fields.values():
                self._validate_type_name(field.type, field.line, field.column)
            callables = [method.declaration for method in info.methods.values()]
            for method in callables:
                if method.return_type != "void":
                    self._validate_type_name(method.return_type, method.line, method.column)
                self._validate_callable_types(method.parameters, method.declarations)
            if info.constructor is not None:
                constructor = info.constructor.declaration
                self._validate_callable_types(constructor.parameters, constructor.declarations)

    def _validate_callable_types(
        self, parameters: tuple[nodes.Parameter, ...], declarations: tuple[nodes.Declaration, ...]
    ) -> None:
        for parameter in parameters:
            self._validate_type_name(parameter.type, parameter.line, parameter.column)
        for declaration in declarations:
            self._validate_type_name(declaration.type, declaration.line, declaration.column)

    def _validate_type_name(self, name: str, line: int, column: int) -> None:
        if name not in ASSIGNABLE_TYPES and name not in self._classes.classes:
            self._errors.append(
                SemanticError(
                    line,
                    column,
                    f"tipo de classe '{name}' não declarado",
                    ERROR_CODE_UNKNOWN_TYPE,
                )
            )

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
            case nodes.Call():
                previous = len(self._expressions.errors)
                self._expressions.check_expression(command.call, allow_void=True)
                self._errors.extend(self._expressions.errors[previous:])
            case nodes.Return():
                self._check_return(command)

    def _check_assign(self, assignment: nodes.Assign) -> None:
        target_type = self._expression_type(assignment.target)
        source_type = self._expression_type(assignment.source)
        if target_type is None or source_type is None:
            return
        if not self._expressions._is_assignable(source_type, target_type):
            self._errors.append(
                SemanticError(
                    assignment.line,
                    assignment.column,
                    f"não é possível atribuir {source_type} a {target_type}",
                    ERROR_CODE_INCOMPATIBLE_CLASS
                    if target_type in self._classes.classes or source_type in self._classes.classes
                    else ERROR_CODE_ASSIGNMENT_TYPE,
                )
            )

    def _check_return(self, statement: nodes.Return) -> None:
        method = self._expressions._current_method
        if method is None:
            if statement.expression is not None:
                self._errors.append(
                    SemanticError(
                        statement.line,
                        statement.column,
                        "main não pode retornar um valor",
                        ERROR_CODE_RETURN,
                    )
                )
            return
        expected = method.return_type
        actual = (
            None if statement.expression is None else self._expression_type(statement.expression)
        )
        valid = (expected == "void" and actual is None) or (
            expected != "void" and actual is not None
        )
        if valid and actual is not None and not self._expressions._is_assignable(actual, expected):
            valid = False
        if not valid:
            self._errors.append(
                SemanticError(
                    statement.line,
                    statement.column,
                    f"return incompatível com tipo {expected}",
                    ERROR_CODE_RETURN,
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
