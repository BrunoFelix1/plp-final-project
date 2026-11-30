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

from clite.ast.nodes import (
    ArrayRef,
    Binary,
    BoolLiteral,
    CharLiteral,
    CliteType,
    Convert,
    Expression,
    FloatLiteral,
    IntLiteral,
    Unary,
    VarRef,
)
from clite.lexer.lexer import Lexer
from clite.lexer.tags import Tag
from clite.lexer.tokens import Token

# ================================================= #
# Constantes do parser
# Essa constante define o código de erro sintático utilizado pelo parser.
# os códigos E2xxx correspondem a erros de sintaxe.
# ================================================= #

SYNTAX_ERROR_CODE = "E2001"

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
# --> como tratar erros de sintaxe
# --> Criamos uma classe de erro específica para o parser.
# --> token: o token em que o problema foi identificado.
# --> message: a descrição do problema
# ================================================= #


class ParserError(Exception):
    def __init__(self, token: Token, message: str) -> None:
        self.code = SYNTAX_ERROR_CODE
        self.line = token.line
        self.column = token.column
        self.message = message
        super().__init__(f"erro {self.code} (linha {self.line}, coluna {self.column}): {message}")


# ================================================= #
# Parser descendente recursivo --> Essa classe é a responsável por analisar as expressões.
# --> O Python cria um objeto Parser.
# --> O construtor recebe "2 + 3".
# --> Lexer(source) cria o analisador léxico.
# --> self.lexer.scan() lê o primeiro token.
# --> self.current passa a guardar esse token.
# ================================================= #


class Parser:
    def __init__(self, source: str) -> None:
        self.lexer = Lexer(source)
        self.current = self.lexer.scan()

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
            raise ParserError(
                self.current,
                f"esperado {tag.name}, encontrado {self.current.tag.name}",
            )
        return self.advance()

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
                raise ParserError(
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
                raise ParserError(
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
            # ======================================================================= #
            # Reconhece uma referência a elemento de array
            # ======================================================================= #
            if self.current.tag == Tag.LBRACKET:
                self.advance()
                index = self.parse_expression()
                self.expect(Tag.RBRACKET)
                return ArrayRef(
                    token.lexeme,
                    index,
                    token.line,
                    token.column,
                )

            return VarRef(token.lexeme, token.line, token.column)
        # ======================================================================= #
        # Tag.LPAREN — Parênteses
        # Esse bloco reconhece: (2 + 3)
        # ======================================================================= #
        if token.tag == Tag.LPAREN:
            self.advance()
            expression = self.parse_expression()
            self.expect(Tag.RPAREN)
            return expression

        raise ParserError(token, f"expressao inesperada: {token.lexeme!r}")
