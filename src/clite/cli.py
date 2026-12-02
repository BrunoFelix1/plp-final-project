# ================================================= #
# CLI - Interface de linha de comando CLite
# Ticket 004 - Esqueleto de pacotes e CLI
# ================================================= #

# ================================================= #
# Imports
# ================================================= #
# argparse: interpreta os comandos do terminal.
# sys: permite enviar mensagens para stderr.
# Path: representa caminhos de arquivos e diretorios.
# ================================================= #

import argparse
import sys
from collections.abc import Iterable
from pathlib import Path

from clite.errors import CliteError, LexicalError, ParserError
from clite.lexer.lexer import tokenize
from clite.lexer.tokens import Token
from clite.parser.parser import DEFAULT_MAX_ERRORS, Parser

# Codigo de saida do ticket 004: comando nao implementado ou arquivo invalido.
EXIT_OK = 0
EXIT_PROGRAM_ERROR = 1
EXIT_USAGE_ERROR = 2


# ================================================= #
# Configuracao dos argumentos
# def --> Declara uma função em Python
# criar_parser --> Nome da função
# () --> Indica que ela não recebe parâmetros
# -> --> Indica o tipo de retorno esperado
# argparse.ArgumentParser --> Classe do objeto retornado
# : --> Inicia o bloco de instruções
# ================================================= #
def positive_int(text: str) -> int:
    """Valida ``--max-errors``: inteiro maior ou igual a 1 (ticket 019)."""
    try:
        value = int(text)
    except ValueError:
        value = 0
    if value < 1:
        raise argparse.ArgumentTypeError(f"esperado inteiro >= 1, recebido {text!r}")
    return value


def criar_parser() -> argparse.ArgumentParser:
    # ================================================= #
    # ArgumentParser --> objeto que sabe interpretar os argumentos fornecidos pelo o usuario no terminal
    # Criando um objeto --> instanciando um objeto --> parâmetro prog="clite"
    # ================================================= #
    parser = argparse.ArgumentParser(
        prog="clite",
        description="Interpretador da linguagem CLite",
    )
    # ================================================= #
    # parser.add_subparsers() é um método da biblio. argparse utilizado para criar subcomandos.
    # cada :
    # clite tokens
    # clite parse
    # clite check
    # clite run
    # --> Cada um representa uma funcionalidade diferente do interpretador.
    # ================================================= #
    subparsers = parser.add_subparsers(
        dest="comando",
        required=True,
    )
    for comando in ("tokens", "parse", "check", "run"):
        # ================================================= #
        #
        # Em cada iteração, o programa executa esse comando abaixo:
        # ================================================= #
        subparser = subparsers.add_parser(
            comando,
            help=f"Executa a etapa {comando} da linguagem CLite",
        )
        subparser.add_argument("arquivo", type=Path)
        if comando != "tokens":
            subparser.add_argument(
                "--max-errors",
                type=positive_int,
                default=DEFAULT_MAX_ERRORS,
                help="recupera-se de erros sintáticos e relata até N (padrão 1)",
            )

    return parser


# ================================================= #
# Validacao do arquivo
# ================================================= #


# ================================================= #
# arquivo: Path dentro do () --> a função recebe um caminho representado por um objeto Path
# -> bool --> vai retornar um valor boleano. Um valor boleano é um true ou false
# ================================================= #
def validar_arquivo(arquivo: Path) -> bool:
    # ================================================= #
    # vamos começar em partes:
    # arquivo.is_file() --> verifica se o caminho aponta para um arquivo regular existente.
    # ================================================= #
    if not arquivo.is_file():
        # ================================================= #
        # É uma f-string. --> O Python substitui {arquivo} pelo valor do caminho recebido.
        # file=sys.stderr --> Direciona a mensagem para o fluxo de erros do processo.
        # ================================================= #
        print(
            f"erro: arquivo não encontrado: {arquivo}",
            file=sys.stderr,
        )
        return False

    return True


# ================================================= #
# Execucao dos comandos
# ================================================= #


# ================================================= #
# A função retorna um inteiro.  type , int é um inteiro
#
# ================================================= #
def format_token(token: Token) -> str:
    """Formata um token como `TAG lexema linha:coluna` (ticket 008)."""
    return f"{token.tag.name} {token.lexeme} {token.line}:{token.column}"


def read_source(arquivo: Path) -> str | None:
    """Lê o fonte; ``None`` (com aviso em stderr) quando não for possível."""
    try:
        return arquivo.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        print(f"erro: não foi possível ler o arquivo: {arquivo}", file=sys.stderr)
        return None


def report_errors(errors: Iterable[CliteError]) -> int:
    """Imprime cada erro no formato único, sem stack trace (ticket 019)."""
    for error in errors:
        print(error, file=sys.stderr)
    return EXIT_PROGRAM_ERROR


def run_tokens(arquivo: Path) -> int:
    """Imprime os tokens do arquivo; um erro léxico não deixa saída parcial."""
    source = read_source(arquivo)
    if source is None:
        return EXIT_USAGE_ERROR
    try:
        tokens = tokenize(source)
    except LexicalError as error:
        return report_errors([error])
    for token in tokens:
        print(format_token(token))
    return EXIT_OK


def run_syntax(arquivo: Path, max_errors: int) -> int:
    """Analisa a sintaxe e relata até ``max_errors`` erros (ticket 019).

    Devolve ``EXIT_OK`` quando a sintaxe está correta; as fases seguintes
    (tickets 017/033) ainda não existem.
    """
    source = read_source(arquivo)
    if source is None:
        return EXIT_USAGE_ERROR
    parser = Parser(source, max_errors=max_errors)
    try:
        parser.parse_program()
    except ParserError:
        return report_errors(parser.errors)
    except LexicalError as error:
        # O lexer não se recupera: mostra o que já foi coletado e encerra.
        return report_errors([*parser.errors, error])
    return EXIT_OK


def executar_comando(args: argparse.Namespace) -> int:
    """Executa o comando; qualquer erro de programa vira linha única, sem trace."""
    try:
        return despachar_comando(args)
    except CliteError as error:
        return report_errors([error])


def despachar_comando(args: argparse.Namespace) -> int:
    if args.comando == "tokens":
        return run_tokens(args.arquivo)
    status = run_syntax(args.arquivo, args.max_errors)
    if status != EXIT_OK:
        return status
    # ================================================= #
    # Mas por que estamos retornando 2 --> Porque o ticket 004 define que, enquanto os comandos não estiverem implementados, a CLI deverá
    # apresentar: E9000 não implementado, E devolver o código de saída 2.
    #
    # ================================================= #
    print("E9000 não implementado", file=sys.stderr)
    return EXIT_USAGE_ERROR
