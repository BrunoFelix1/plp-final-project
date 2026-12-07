# =========================================================== #
# Binary	    Representar uma operação com dois operandos, como 2 + 3
# Unary	        Representar uma operação com um operando, como -x
# IntLiteral	Representar um número inteiro
# FloatLiteral	Representar um número decimal
# BoolLiteral	Representar true ou false
# CharLiteral	Representar um caractere
# VarRef	    Representar uma variável, como x
# ArrayRef	    Representar um acesso a array, como v[i]
# Convert	    Representar uma conversão, como int(3.5)
# Expression	Definir os tipos de nós aceitos como expressões
# CliteType	    Definir os nomes de tipos primitivos válidos
# Lexer	        Ler o código-fonte e produzir tokens
# Tag	        Identificar a categoria de cada token
# Token	        Guardar categoria, lexema, linha e coluna
# =========================================================== #

from collections.abc import Callable
from typing import cast

from clite.ast.nodes import (
    ArrayDecl,
    ArrayRef,
    Assign,
    Binary,
    Block,
    BoolLiteral,
    Call,
    CharLiteral,
    ClassDecl,
    CliteType,
    Command,
    ConstructorDecl,
    Convert,
    Declaration,
    Expression,
    FieldDecl,
    FloatLiteral,
    If,
    IntLiteral,
    MemberAccess,
    MethodCall,
    MethodDecl,
    NewObject,
    Parameter,
    Print,
    PrintExpression,
    Program,
    Return,
    Skip,
    ThisRef,
    Unary,
    VarDecl,
    VarRef,
    While,
)
from clite.errors import ParserError
from clite.lexer.lexer import Lexer
from clite.lexer.tags import Tag
from clite.lexer.tokens import Token

# ================================================= #
# Constantes do parser
# ================================================= #

# Limite padrao de erros: 1 preserva a politica de parar no primeiro (D-12).
DEFAULT_MAX_ERRORS = 1

# Pontos de sincronizacao do modo panico (D-22): o parser descarta tokens ate
# um destes. Comando tambem para em inicio de comando; declaracao so em ';'.
DECLARATION_SYNC_STOPS = frozenset({Tag.RBRACE, Tag.EOF})
COMMAND_SYNC_STOPS = DECLARATION_SYNC_STOPS | frozenset(
    {Tag.IDENT, Tag.THIS, Tag.IF_STATEMENT, Tag.WHILE, Tag.LBRACE, Tag.PRINT, Tag.RETURN}
)

OR_OPERATORS = frozenset({Tag.LOGICAL_OR})
AND_OPERATORS = frozenset({Tag.LOGICAL_AND})
EQUALITY_OPERATORS = frozenset({Tag.EQUAL, Tag.NOT_EQUAL})
RELATIONAL_OPERATORS = frozenset(
    {
        Tag.LESS_THAN,
        Tag.LESS_EQUAL,
        Tag.GREATER_THAN,
        Tag.GREATER_EQUAL,
    }
)
# ==================================================================== #
# frozenset é um conjunto imutável do Python.
# Ele armazena os operadores de adição e subtração, mas não permite adicionar ou remover elementos posteriormente
# ==================================================================== #

ADDITIVE_OPERATORS = frozenset({Tag.PLUS, Tag.MINUS})
MULTIPLICATIVE_OPERATORS = frozenset(
    {
        Tag.STAR,
        Tag.SLASH,
        Tag.PERCENT,
    }
)
UNARY_OPERATORS = frozenset({Tag.MINUS, Tag.NOT})
# ==================================================================== #
# CONVERSION_TYPES --> Isso é um dicionário. --> Ele relaciona cada token
# de tipo primitivo à representação desse tipo na AST.
# ==================================================================== #
CONVERSION_TYPES: dict[Tag, CliteType] = {
    Tag.INT: "int",
    Tag.FLOAT: "float",
    Tag.CHAR: "char",
    Tag.BOOL: "bool",
}


# ================================================= #
# Erros sintaticos.
# --> A classe ParserError vive em clite.errors (raiz CliteError).
# --> token: o token em que o problema foi identificado.
# --> message: a descrição do problema
# ================================================= #


def syntax_error(token: Token, message: str) -> ParserError:
    return ParserError(token.line, token.column, message)


class _ErrorLimitError(Exception):
    """Sinal interno: o limite de erros foi atingido, desfaz a pilha toda."""


# ================================================= #
# Parser descendente recursivo --> Essa classe é a responsável por analisar as expressões.
# --> O Python cria um objeto Parser.
# --> O construtor recebe "2 + 3".
# --> Lexer(source) cria o analisador léxico.
# --> self.lexer.scan() lê o primeiro token.
# --> self.current passa a guardar esse token.
# ================================================= #


class Parser:
    def __init__(self, source: str, max_errors: int = DEFAULT_MAX_ERRORS) -> None:
        self.lexer = Lexer(source)
        self.current = self.lexer.scan()
        self.max_errors = max_errors
        self.errors: list[ParserError] = []

    # ======================================================================= #
    # Esse método avança para o próximo token.
    # ======================================================================= #
    def advance(self) -> Token:
        token = self.current
        self.current = self.lexer.scan()
        return token

    # ======================================================================= #
    # O expect() significa: espero encontrar determinado tipo de token nesta posição.
    # ======================================================================= #
    def expect(self, tag: Tag) -> Token:
        if self.current.tag != tag:
            raise syntax_error(
                self.current,
                f"esperado {tag.name}, encontrado {self.current.tag.name}",
            )
        return self.advance()

    # ================================================= #
    # Recuperacao de erros em modo panico (Compiladores 4.4, D-22).
    # --> _record guarda o erro, sem repetir a mesma posicao.
    # --> _recover tenta uma unidade (declaracao ou comando); se falhar,
    #     registra, sincroniza e deixa o laco seguir.
    # --> _synchronize descarta tokens ate um ponto seguro e sempre
    #     consome ao menos um token, o que garante que o parser termina.
    # ================================================= #
    def _record(self, error: ParserError) -> None:
        position = (error.code, error.line, error.column)
        if all(position != (e.code, e.line, e.column) for e in self.errors):
            self.errors.append(error)

    def _recover[T](self, parse_unit: Callable[[], T], stops: frozenset[Tag]) -> T | None:
        start = self.current
        try:
            return parse_unit()
        except ParserError as error:
            self._record(error)
        if len(self.errors) >= self.max_errors:
            raise _ErrorLimitError
        self._synchronize(start, stops)
        return None

    def _synchronize(self, start: Token, stops: frozenset[Tag]) -> None:
        if self.current is start and self.current.tag != Tag.EOF:
            self.advance()
        while self.current.tag not in stops:
            if self.advance().tag == Tag.SEMICOLON:
                return

    # ================================================= #
    # parse_program() --> Levanta o primeiro erro; a lista completa fica
    # em self.errors (ate max_errors, padrao 1).
    # ================================================= #
    def parse_program(self) -> Program:
        try:
            program = self._parse_program()
        except ParserError as error:
            self._record(error)
        except _ErrorLimitError:
            pass
        else:
            if not self.errors:
                return program
        raise self.errors[0]

    # ================================================= #
    # _parse_program() --> Reconhece a estrutura completa de um programa CLite.
    #
    # ================================================= #
    def _parse_program(self) -> Program:
        # ================================================= #
        # parse_declarations() --> Reconhece as declaracoes.
        # parse_commands() --> Reconhece os comandos.
        # ================================================= #
        # Essas duas etapas constroem as listas utilizadas
        # para formar o no Program da AST.
        # ================================================= #
        classes: list[ClassDecl] = []
        while self.current.tag == Tag.CLASS:
            classes.append(self.parse_class())
        start_token = self.expect(Tag.INT)
        # ================================================= #
        # expect() --> Verifica se o proximo token corresponde
        # ao esperado pela gramatica CLite.
        # Se encontrar outro token, gera ParserError.
        # ================================================= #
        self.expect(Tag.MAIN)
        self.expect(Tag.LPAREN)
        self.expect(Tag.RPAREN)
        self.expect(Tag.LBRACE)

        declarations = self.parse_declarations()
        commands = self.parse_commands()

        self.expect(Tag.RBRACE)
        self.expect(Tag.EOF)

        return Program(
            declarations=tuple(declarations),
            commands=tuple(commands),
            line=start_token.line,
            column=start_token.column,
            classes=tuple(classes),
        )

    def parse_type(self, allow_void: bool = False) -> str:
        primitive = {Tag.INT: "int", Tag.FLOAT: "float", Tag.CHAR: "char", Tag.BOOL: "bool"}
        if self.current.tag in primitive:
            return primitive[self.advance().tag]
        if allow_void and self.current.tag == Tag.VOID:
            self.advance()
            return "void"
        token = self.expect(Tag.IDENT)
        return token.lexeme

    def parse_class(self) -> ClassDecl:
        start = self.expect(Tag.CLASS)
        name = self.expect(Tag.IDENT)
        parent: str | None = None
        if self.current.tag == Tag.EXTENDS:
            self.advance()
            parent = self.expect(Tag.IDENT).lexeme
        self.expect(Tag.LBRACE)
        members: list[FieldDecl | MethodDecl | ConstructorDecl] = []
        while self.current.tag != Tag.RBRACE:
            if self.current.tag == Tag.IDENT and self._lookahead_is(Tag.LPAREN):
                constructor_name = self.expect(Tag.IDENT)
                members.append(self.parse_constructor(constructor_name))
                continue
            member_type = self.parse_type(allow_void=True)
            member_name = self.expect(Tag.IDENT)
            if self.current.tag == Tag.LPAREN:
                members.append(self.parse_method(member_type, member_name))
            else:
                if member_type == "void":
                    raise syntax_error(member_name, "esperava membro, encontrou void")
                members.extend(self.parse_fields(member_type, member_name))
        self.expect(Tag.RBRACE)
        return ClassDecl(name.lexeme, parent, tuple(members), start.line, start.column)

    def parse_fields(self, type_name: str, first: Token) -> list[FieldDecl]:
        fields: list[FieldDecl] = []
        while True:
            size: int | None = None
            if self.current.tag == Tag.LBRACKET:
                if type_name not in CONVERSION_TYPES.values():
                    raise syntax_error(first, "arrays de objetos não fazem parte de CLite")
                self.advance()
                size = int(self.expect(Tag.INT_LITERAL).lexeme)
                self.expect(Tag.RBRACKET)
            fields.append(FieldDecl(first.lexeme, type_name, size, first.line, first.column))  # type: ignore[arg-type]
            if self.current.tag != Tag.COMMA:
                break
            self.advance()
            first = self.expect(Tag.IDENT)
        self.expect(Tag.SEMICOLON)
        return fields

    def parse_method(self, return_type: str, name: Token) -> MethodDecl:
        self.expect(Tag.LPAREN)
        parameters: list[Parameter] = []
        if self.current.tag != Tag.RPAREN:
            while True:
                parameter_type = self.parse_type()
                parameter = self.expect(Tag.IDENT)
                parameters.append(
                    Parameter(parameter.lexeme, parameter_type, parameter.line, parameter.column)
                )
                if self.current.tag != Tag.COMMA:
                    break
                self.advance()
        self.expect(Tag.RPAREN)
        self.expect(Tag.LBRACE)
        declarations = self.parse_declarations()
        commands = self.parse_commands()
        self.expect(Tag.RBRACE)
        return MethodDecl(
            name.lexeme,
            return_type,
            tuple(parameters),
            tuple(declarations),
            tuple(commands),
            name.line,
            name.column,
        )

    def parse_constructor(self, name: Token) -> ConstructorDecl:
        self.expect(Tag.LPAREN)
        parameters: list[Parameter] = []
        if self.current.tag != Tag.RPAREN:
            while True:
                parameter_type = self.parse_type()
                parameter = self.expect(Tag.IDENT)
                parameters.append(
                    Parameter(parameter.lexeme, parameter_type, parameter.line, parameter.column)
                )
                if self.current.tag != Tag.COMMA:
                    break
                self.advance()
        self.expect(Tag.RPAREN)
        self.expect(Tag.LBRACE)
        declarations = self.parse_declarations()
        commands = self.parse_commands()
        self.expect(Tag.RBRACE)
        return ConstructorDecl(
            name.lexeme,
            tuple(parameters),
            tuple(declarations),
            tuple(commands),
            name.line,
            name.column,
        )

    # ================================================= #
    # Ticket 011 - Declaracoes de variaveis e arrays
    # parse_declarations() --> Reconhece zero ou mais
    # declaracoes existentes no inicio do programa.
    # ================================================= #
    # declarations --> Lista que armazena os nos
    # VarDecl e ArrayDecl.
    # ================================================= #
    # while --> Continua enquanto o token atual
    # representar um tipo primitivo valido.
    # ================================================= #
    # extend() --> Adiciona todos os elementos
    # retornados por parse_declaration() na lista.
    # ================================================= #
    def parse_declarations(self) -> list[Declaration]:
        declarations: list[Declaration] = []

        while self.current.tag in CONVERSION_TYPES or (
            self.current.tag == Tag.IDENT and self._lookahead_is(Tag.IDENT)
        ):
            parsed = self._recover(self.parse_declaration, DECLARATION_SYNC_STOPS)
            declarations.extend(parsed or [])

        return declarations

    # ================================================= #
    # parse_declaration() --> Reconhece uma declaracao
    # completa, incluindo seu tipo e identificadores.
    # ================================================= #
    # Exemplo: int a, b[3];
    # ================================================= #
    # type_token --> Guarda o token que representa o tipo.
    # variable_type --> Obtém o tipo correspondente
    # utilizando o dicionario CONVERSION_TYPES.
    # ================================================= #
    # Declaration --> Permite representar tanto
    # VarDecl quanto ArrayDecl.
    # ================================================= #
    def parse_declaration(self) -> list[Declaration]:
        variable_type = self.parse_type()

        declarations: list[Declaration] = []
        declaration: Declaration
        # ================================================= #
        # while True --> Permite reconhecer varios
        # identificadores na mesma declaracao.
        # ================================================= #
        # Exemplo: int a, b, c;
        # ================================================= #
        # O loop termina quando nao encontra
        # outra virgula separando identificadores.
        # ================================================= #
        while True:
            name_token = self.expect(Tag.IDENT)
            # ================================================= #
            # Tag.LBRACKET --> Identifica o colchete [.
            # ================================================= #
            # Se encontrar [, o identificador representa
            # uma declaracao de array.
            # ================================================= #
            # Tag.INT_LITERAL --> Exige um numero inteiro
            # literal para determinar o tamanho do array.
            # ================================================= #
            # Tag.RBRACKET --> Exige o fechamento ].
            # ================================================= #
            if self.current.tag == Tag.LBRACKET:
                if variable_type not in CONVERSION_TYPES.values():
                    raise syntax_error(name_token, "arrays de objetos não fazem parte de CLite")
                self.advance()

                size_token = self.expect(Tag.INT_LITERAL)
                self.expect(Tag.RBRACKET)

                declaration = ArrayDecl(
                    name=name_token.lexeme,
                    type=cast(CliteType, variable_type),
                    size=int(size_token.lexeme),
                    line=name_token.line,
                    column=name_token.column,
                )
            # ================================================= #
            # else --> Se nao existir um colchete,
            # o identificador representa uma variavel simples.
            # ================================================= #
            # VarDecl --> Cria um no da AST contendo
            # o nome, tipo, linha e coluna da variavel.
            # ================================================= #
            else:
                declaration = VarDecl(
                    name=name_token.lexeme,
                    type=cast(CliteType, variable_type),
                    line=name_token.line,
                    column=name_token.column,
                )

            declarations.append(declaration)

            if self.current.tag != Tag.COMMA:
                break

            self.advance()

        self.expect(Tag.SEMICOLON)

        return declarations

    # ================================================= #
    # Ticket 011 - Parser de programa
    # parse_program() --> Reconhece a estrutura completa de um programa CLite.
    # EOF --> End Of File, indica o fim do arquivo.
    # Program --> No da AST que armazena declaracoes
    # e comandos do programa.
    # ================================================= #
    def parse_commands(self) -> list[Command]:
        commands: list[Command] = []

        while self.current.tag not in {Tag.RBRACE, Tag.EOF}:
            command = self._recover(self.parse_command, COMMAND_SYNC_STOPS)
            if command is not None:
                commands.append(command)

        return commands

    # ================================================= #
    # parse_command() --> Identifica qual tipo de comando
    # deve ser reconhecido pelo parser.
    # ================================================= #
    # O parser utiliza o token atual para escolher
    # qual metodo sera executado.
    # ================================================= #
    # SEMICOLON --> Comando vazio, representado por Skip.
    # LBRACE --> Inicio de um bloco de comandos.
    # IDENT --> Inicio de uma atribuicao.
    # IF_STATEMENT --> Estrutura condicional if.
    # WHILE --> Estrutura de repeticao while.
    # ================================================= #
    # Se nenhum caso for reconhecido, gera ParserError.
    # ================================================= #
    def parse_command(self) -> Command:
        if self.current.tag == Tag.SEMICOLON:
            token = self.advance()
            return Skip(line=token.line, column=token.column)

        if self.current.tag == Tag.LBRACE:
            return self.parse_block()

        if self.current.tag == Tag.IDENT:
            if self._starts_call():
                expression = self.parse_expression()
                if not isinstance(expression, MethodCall):
                    raise syntax_error(self.current, "esperava chamada, encontrou expressão")
                self.expect(Tag.SEMICOLON)
                return Call(expression, expression.line, expression.column)
            return self.parse_assignment()

        if self.current.tag == Tag.THIS:
            token = self.advance()
            self.expect(Tag.DOT)
            member = self.expect(Tag.IDENT)
            target: VarRef | ArrayRef | MemberAccess = MemberAccess(
                ThisRef(token.line, token.column), member.lexeme, member.line, member.column
            )
            while cast(Tag, self.current.tag) == Tag.DOT:
                self.advance()
                member = self.expect(Tag.IDENT)
                target = MemberAccess(target, member.lexeme, member.line, member.column)
            self.expect(Tag.ASSIGN)
            source = self.parse_expression()
            self.expect(Tag.SEMICOLON)
            return Assign(target, source, token.line, token.column)

        if self.current.tag == Tag.RETURN:
            return self.parse_return()

        if self.current.tag == Tag.IF_STATEMENT:
            return self.parse_if()

        if self.current.tag == Tag.WHILE:
            return self.parse_while()
        # ================================================= #
        # Ticket 017 - Reconhecimento do comando Print
        #
        # Tag.PRINT --> Identifica a palavra reservada print.
        # parse_print() --> Processa a instrucao completa.
        # ================================================= #
        if self.current.tag == Tag.PRINT:
            return self.parse_print()

        raise syntax_error(self.current, "comando inesperado")

    def _lookahead_is(self, tag: Tag) -> bool:
        state = (self.lexer._index, self.lexer._line, self.lexer._column)
        token = self.lexer.scan()
        self.lexer._index, self.lexer._line, self.lexer._column = state
        return token.tag == tag

    def _starts_call(self) -> bool:
        state = (self.lexer._index, self.lexer._line, self.lexer._column)
        token = self.lexer.scan()
        if token.tag == Tag.LPAREN:
            result = True
        elif token.tag == Tag.DOT:
            self.lexer.scan()
            result = self.lexer.scan().tag == Tag.LPAREN
        else:
            result = False
        self.lexer._index, self.lexer._line, self.lexer._column = state
        return result

    def parse_return(self) -> Return:
        token = self.expect(Tag.RETURN)
        expression = None if self.current.tag == Tag.SEMICOLON else self.parse_expression()
        self.expect(Tag.SEMICOLON)
        return Return(expression, token.line, token.column)

    def parse_call_command(self) -> Call:
        call = self.parse_call()
        self.expect(Tag.SEMICOLON)
        return Call(call, call.line, call.column)

    def parse_call(self) -> MethodCall:
        name = self.expect(Tag.IDENT)
        self.expect(Tag.LPAREN)
        args = self.parse_arguments()
        self.expect(Tag.RPAREN)
        return MethodCall(name.lexeme, tuple(args), None, name.line, name.column)

    def parse_arguments(self) -> list[Expression]:
        args: list[Expression] = []
        if self.current.tag != Tag.RPAREN:
            while True:
                args.append(self.parse_expression())
                if self.current.tag != Tag.COMMA:
                    break
                self.advance()
        return args

    # ================================================= #
    # parse_block() --> Reconhece um bloco de comandos.
    # ================================================= #
    # LBRACE --> Exige a chave de abertura {.
    # parse_commands() --> Reconhece os comandos internos.
    # RBRACE --> Exige a chave de fechamento }.
    # ================================================= #
    # Block --> Cria um no da AST contendo os comandos.
    # ================================================= #
    # O bloco termina com } e nao exige ponto e virgula.
    # ================================================= #

    def parse_block(self) -> Block:
        start_token = self.expect(Tag.LBRACE)
        commands = self.parse_commands()
        self.expect(Tag.RBRACE)

        return Block(
            commands=tuple(commands),
            line=start_token.line,
            column=start_token.column,
        )

    # ================================================= #
    # parse_assignment() --> Reconhece uma atribuicao.
    # ================================================= #
    # IDENT --> Identificador que recebe o valor.
    # target --> Alvo da atribuicao.
    # ================================================= #
    # VarRef --> Referencia uma variavel simples.
    # ArrayRef --> Referencia um elemento de array.
    # ================================================= #
    # ASSIGN --> Exige o operador de atribuicao =.
    # source --> Expressao atribuida ao identificador.
    # ================================================= #

    def parse_assignment(self) -> Assign:
        token = self.expect(Tag.IDENT)

        target: VarRef | ArrayRef | MemberAccess = VarRef(
            name=token.lexeme,
            line=token.line,
            column=token.column,
        )
        # ================================================= #
        # Se encontrar [, o alvo representa um elemento
        # de array, e nao uma variavel simples.
        # ================================================= #
        # parse_expression() --> Reconhece a expressao
        # utilizada como indice do array.
        # ================================================= #
        # Exemplo: v[i + 1] = 10;
        # ================================================= #

        if self.current.tag == Tag.LBRACKET:
            self.advance()
            index = self.parse_expression()
            self.expect(Tag.RBRACKET)

            target = ArrayRef(
                name=token.lexeme,
                index=index,
                line=token.line,
                column=token.column,
            )
        elif self.current.tag == Tag.DOT:
            self.advance()
            member = self.expect(Tag.IDENT)
            target = MemberAccess(target, member.lexeme, member.line, member.column)
            while self.current.tag == Tag.DOT:
                self.advance()
                member = self.expect(Tag.IDENT)
                target = MemberAccess(target, member.lexeme, member.line, member.column)

        self.expect(Tag.ASSIGN)
        source = self.parse_expression()
        self.expect(Tag.SEMICOLON)
        # ================================================= #
        # expect(Tag.ASSIGN) --> Exige o operador =.
        # parse_expression() --> Reconhece o valor atribuido.
        # expect(Tag.SEMICOLON) --> Exige o ponto e virgula.
        # ================================================= #
        # Assign --> Cria o no de atribuicao na AST.
        # ================================================= #

        return Assign(
            target=target,
            source=source,
            line=token.line,
            column=token.column,
        )

    # ================================================= #
    # parse_if() --> Reconhece estruturas condicionais.
    # ================================================= #
    # IF_STATEMENT --> Identifica a palavra reservada if.
    # test --> Expressao utilizada como condicao.
    # then --> Comando executado no ramo verdadeiro.
    # else_branch --> Comando opcional do ramo alternativo.
    # ================================================= #

    def parse_if(self) -> If:
        start_token = self.expect(Tag.IF_STATEMENT)

        self.expect(Tag.LPAREN)
        test = self.parse_expression()
        self.expect(Tag.RPAREN)
        # ================================================= #
        # parse_command() --> Reconhece o comando executado
        # quando a condicao do if for verdadeira.
        # ================================================= #
        # Esse comando pode ser uma atribuicao,
        # um bloco ou ate mesmo outro if.
        # ================================================= #
        then = self.parse_command()

        else_branch: Command | None = None
        # ================================================= #
        # Problema do else pendente (dangling else).
        # ================================================= #
        # O else deve pertencer ao if mais interno
        # que ainda nao possui um ramo else.
        # ================================================= #
        # Como parse_command() reconhece completamente
        # um if interno antes de retornar, o else interno
        # sera consumido por esse if.
        # ================================================= #
        # Isso evita associar o else ao if externo
        # de maneira incorreta.
        # ================================================= #
        if self.current.tag == Tag.ELSE:
            self.advance()
            else_branch = self.parse_command()

        return If(
            test=test,
            then=then,
            else_branch=else_branch,
            line=start_token.line,
            column=start_token.column,
        )

    # ================================================= #
    # Ticket 017 - Parser da instrucao Print
    #
    # Reconhece a estrutura: print(expressao);
    #
    # expect() --> Confirma e consome o token esperado.
    # parse_expression() --> Constroi a AST da expressao.
    # Print() --> Cria o no de impressao.
    # ================================================= #

    def parse_print(self) -> Print:
        token = self.expect(Tag.PRINT)

        self.expect(Tag.LPAREN)
        expression = self.parse_expression()
        self.expect(Tag.RPAREN)
        self.expect(Tag.SEMICOLON)

        return Print(
            expression=expression,
            line=token.line,
            column=token.column,
        )

    # ================================================= #
    # parse_while() --> Reconhece estruturas de repeticao.
    # ================================================= #
    # WHILE --> Identifica a palavra reservada while.
    # test --> Expressao utilizada como condicao.
    # body --> Comando que representa o corpo do laco.
    # ================================================= #
    # O corpo pode ser um unico comando ou um bloco.
    # ================================================= #
    # While --> Cria o no correspondente na AST.
    # ================================================= #

    def parse_while(self) -> While:
        start_token = self.expect(Tag.WHILE)

        self.expect(Tag.LPAREN)
        test = self.parse_expression()
        self.expect(Tag.RPAREN)

        body = self.parse_command()

        return While(
            test=test,
            body=body,
            line=start_token.line,
            column=start_token.column,
        )

    # ======================================================================= #
    # Essa função inicia o reconhecimento pelo nível de menor precedência definido no parser: o operador lógico OU (||).
    # ======================================================================= #
    def parse_expression(self) -> Expression:
        return self.parse_or()

    # ================================================= #
    # Operadores logicos --> Operador lógico OU (||)
    # --> Esse método reconhece expressões com o operador lógico OU.
    # ================================================= #

    def parse_or(self) -> Expression:
        left = self.parse_and()
        # ======================================================================= #
        # while --> vai reconhecer todos os operadores logicos e agrupa-los a esquerda
        # ======================================================================= #
        while self.current.tag in OR_OPERATORS:
            operator = self.advance()
            right = self.parse_and()
            left = Binary(
                operator.lexeme,
                left,
                right,
                operator.line,
                operator.column,
            )

        return left

    # ======================================================================= #
    # Operador lógico E (&&)
    # ======================================================================= #
    def parse_and(self) -> Expression:
        left = self.parse_equality()
        # ======================================================================= #
        # ele consegue construir toda a expressão b && c primeiro e retorna a esquerda
        # ======================================================================= #
        while self.current.tag in AND_OPERATORS:
            operator = self.advance()
            right = self.parse_equality()
            left = Binary(
                operator.lexeme,
                left,
                right,
                operator.line,
                operator.column,
            )

        return left

    # ================================================= #
    # Igualdade - nao associativa
    # parse_equality() — Igualdade (==, !=)
    # ================================================= #

    def parse_equality(self) -> Expression:
        left = self.parse_relational()
        # ======================================================================= #
        # Utilização do IF, requisito do ticket 010 que
        # determina que operadores de igualdade não podem ser encadeados.
        # ======================================================================= #
        if self.current.tag in EQUALITY_OPERATORS:
            operator = self.advance()
            right = self.parse_relational()
            left = Binary(
                operator.lexeme,
                left,
                right,
                operator.line,
                operator.column,
            )
            # ======================================================================= #
            # Depois de construir a primeira igualdade, o parser verifica se existe outro operador de igualdade.
            # ======================================================================= #
            if self.current.tag in EQUALITY_OPERATORS:
                raise syntax_error(
                    self.current,
                    "operadores de igualdade nao podem ser encadeados",
                )

        return left

    # ================================================= #
    # Relacionais - nao associativos
    # Esse método reconhece operadores de comparação:
    # <	    Menor que
    # <=	Menor ou igual
    # >	    Maior que
    # >=	Maior ou igual
    # ================================================= #

    def parse_relational(self) -> Expression:
        left = self.parse_additive()

        if self.current.tag in RELATIONAL_OPERATORS:
            operator = self.advance()
            right = self.parse_additive()
            left = Binary(operator.lexeme, left, right, operator.line, operator.column)

            if self.current.tag in RELATIONAL_OPERATORS:
                raise syntax_error(
                    self.current,
                    "operadores relacionais nao podem ser encadeados",
                )
        return left

    # ================================================= #
    # Operadores aritmeticos - Soma e subtração
    # reconhece as operações de "+" e "-"
    # ================================================= #

    def parse_additive(self) -> Expression:
        left = self.parse_multiplicative()
        # ======================================================================= #
        # while --> Porque é permitido repetir esses operadores.
        # Note-se que left vai sendo atualizado.
        # O left anterior se torna o operando esquerdo da nova operação.
        # ======================================================================= #
        while self.current.tag in ADDITIVE_OPERATORS:
            operator = self.advance()
            right = self.parse_multiplicative()
            left = Binary(
                operator.lexeme,
                left,
                right,
                operator.line,
                operator.column,
            )

        return left

    # ======================================================================= #
    # Operador de multiplicação — Multiplicação, divisão e resto
    # --> reconhece "*" ,"/" , "%"
    # ======================================================================= #
    def parse_multiplicative(self) -> Expression:
        left = self.parse_unary()
        # ======================================================================= #
        # Depois devolve esse nó para parse_additive(), que encontra o operador + e constrói a soma.
        # ======================================================================= #
        while self.current.tag in MULTIPLICATIVE_OPERATORS:
            operator = self.advance()
            right = self.parse_unary()
            left = Binary(
                operator.lexeme,
                left,
                right,
                operator.line,
                operator.column,
            )

        return left

    # ================================================= #
    # Operadores unarios e conversoes
    # parse_unary(self) --> Operadores que recebem um operando
    # ================================================= #

    def parse_unary(self) -> Expression:
        # ======================================================================= #
        # Isso é recursão.
        # Permite reconhecer operadores unários consecutivos
        # ======================================================================= #
        if self.current.tag in UNARY_OPERATORS:
            operator = self.advance()
            operand = self.parse_unary()
            # ======================================================================= #
            # O parser constrói: A recursão termina quando encontra algo que não seja um operador unário.
            # ======================================================================= #
            return Unary(
                operator.lexeme,
                operand,
                operator.line,
                operator.column,
            )
        # ======================================================================= #
        # Esse código reconhece expressões como:
        #   int(3.5)
        # float(10)
        # bool(x)
        # ======================================================================= #
        if self.current.tag in CONVERSION_TYPES:
            token = self.advance()
            target_type = CONVERSION_TYPES[token.tag]
            self.expect(Tag.LPAREN)
            operand = self.parse_expression()
            self.expect(Tag.RPAREN)
            return Convert(
                target_type,
                operand,
                token.line,
                token.column,
            )

        return self.parse_primary()

    # ================================================= #
    # Literais, variaveis, arrays e parenteses
    # parse_primary() — Elementos básicos da expressão --> Esse método reconhece os componentes mais básicos da linguagem.
    # ================================================= #

    def parse_primary(self) -> Expression:
        token = self.current
        # ======================================================================= #
        # Reconhece números inteiros
        # ======================================================================= #
        if token.tag == Tag.INT_LITERAL:
            self.advance()
            return IntLiteral(int(token.lexeme), token.line, token.column)
        # ======================================================================= #
        # Reconhece valores decimais, como 3.14.
        # ======================================================================= #
        if token.tag == Tag.FLOAT_LITERAL:
            self.advance()
            return FloatLiteral(float(token.lexeme), token.line, token.column)
        # ======================================================================= #
        # Reconhece valores booleanos. Produz True quando o token é true e False quando é false.
        # ======================================================================= #
        if token.tag in {Tag.TRUE, Tag.FALSE}:
            self.advance()
            return BoolLiteral(
                token.tag == Tag.TRUE,
                token.line,
                token.column,
            )
        # ======================================================================= #
        # Reconhece caracteres:
        # ======================================================================= #
        if token.tag == Tag.CHAR_LITERAL:
            self.advance()
            return CharLiteral(
                token.lexeme[1:-1],
                token.line,
                token.column,
            )
        # ======================================================================= #
        # Verifica se o token é um identificador.
        # ======================================================================= #
        if token.tag == Tag.IDENT:
            self.advance()
            next_tag = self.current.tag
            if next_tag == Tag.LPAREN:
                self.advance()
                arguments = self.parse_arguments()
                self.expect(Tag.RPAREN)
                return MethodCall(token.lexeme, tuple(arguments), None, token.line, token.column)
            # ======================================================================= #
            # Reconhece uma referência a elemento de array
            # ======================================================================= #
            if self.current.tag == Tag.LBRACKET:
                self.advance()
                index = self.parse_expression()
                self.expect(Tag.RBRACKET)
                expression: Expression = ArrayRef(
                    token.lexeme,
                    index,
                    token.line,
                    token.column,
                )
            else:
                expression = VarRef(token.lexeme, token.line, token.column)
            return self.parse_postfix(expression)

        if token.tag == Tag.THIS:
            self.advance()
            return self.parse_postfix(ThisRef(token.line, token.column))

        if token.tag == Tag.NEW:
            self.advance()
            class_name = self.expect(Tag.IDENT)
            self.expect(Tag.LPAREN)
            arguments = self.parse_arguments()
            self.expect(Tag.RPAREN)
            return self.parse_postfix(
                NewObject(class_name.lexeme, tuple(arguments), token.line, token.column)
            )
        # ================================================= #
        # Ticket 017 - Print usado como expressao
        #
        # DECISAO ARQUITETURAL:
        # Embora print nao seja uma expressao valida,
        # o parser reconhece esta estrutura para
        # encaminhar a rejeicao ao checker.
        #
        # Nao consumir SEMICOLON aqui: ele pertence
        # ao comando externo, como uma atribuicao.
        # ================================================= #

        if self.current.tag == Tag.PRINT:
            token = self.advance()

            self.expect(Tag.LPAREN)
            expression = self.parse_expression()
            self.expect(Tag.RPAREN)

            return PrintExpression(
                expression=expression,
                line=token.line,
                column=token.column,
            )

        # ======================================================================= #
        # Tag.LPAREN — Parênteses
        # Esse bloco reconhece: (2 + 3)
        # ======================================================================= #
        if token.tag == Tag.LPAREN:
            self.advance()
            expression = self.parse_expression()
            self.expect(Tag.RPAREN)
            return expression

        raise syntax_error(token, f"expressao inesperada: {token.lexeme!r}")

    def parse_postfix(self, expression: Expression) -> Expression:
        while self.current.tag == Tag.DOT:
            self.advance()
            name = self.expect(Tag.IDENT)
            next_tag = cast(Tag, self.current.tag)
            if next_tag == Tag.LPAREN:
                self.advance()
                arguments = self.parse_arguments()
                self.expect(Tag.RPAREN)
                expression = MethodCall(
                    name.lexeme, tuple(arguments), expression, name.line, name.column
                )
            else:
                expression = MemberAccess(expression, name.lexeme, name.line, name.column)
        return expression

    # ================================================= #
    # Entrada principal --> Esse é o método principal para analisar uma expressão completa.
    # --> Chama parse_expression() para construir a AST.
    # --> Confirma que chegou ao final da entrada (EOF).
    # --> Devolve a árvore construída.
    # ================================================= #

    def parse(self) -> Expression:
        expression = self.parse_expression()
        self.expect(Tag.EOF)
        return expression
