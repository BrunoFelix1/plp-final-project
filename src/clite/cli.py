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
import json
import sys
from collections.abc import Iterable
from pathlib import Path

from clite import __version__
from clite.ast.nodes import Program
from clite.ast.printer import to_dict, to_text
from clite.errors import CliteError, LexicalError, ParserError, RuntimeCliteError
from clite.interpreter.evaluator import Evaluator
from clite.lexer.lexer import tokenize
from clite.lexer.tokens import Token
from clite.parser.parser import DEFAULT_MAX_ERRORS, Parser
from clite.semantic.checker import check_program
from clite.values import BoolValue, State, Undef, type_of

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
    parser.add_argument(
        "--version",
        action="version",
        version=f"%(prog)s {__version__}",
        help="exibe a versão instalada",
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
    # ================================================= #
    # Ticket 017 - [Inicio] - Configuracao dos subcomandos
    # ================================================= #

    for comando in ("tokens", "parse", "check", "run"):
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

        if comando in {"parse", "check"}:
            subparser.add_argument(
                "--json",
                action="store_true",
                help="produz uma saída JSON estruturada",
            )

        # ================================================= #
        # --dump-state --> Opcao exclusiva do comando run.
        #
        # action="store_true" --> Retorna True quando
        # o usuario informa --dump-state no terminal.
        #
        # Sem a opcao, o valor sera False.
        # ================================================= #

        if comando == "run":
            subparser.add_argument(
                "--dump-state",
                action="store_true",
                help="Exibe o estado final das variaveis",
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


def error_document(errors: Iterable[CliteError]) -> dict[str, object]:
    """Cria o documento JSON comum aos erros de parse e check."""
    return {
        "ok": False,
        "errors": [
            {
                "code": error.code,
                "line": error.line,
                "column": error.column,
                "message": error.message,
            }
            for error in errors
        ],
    }


def report_json_errors(errors: Iterable[CliteError]) -> int:
    print(json.dumps(error_document(errors), ensure_ascii=False, sort_keys=True))
    return EXIT_PROGRAM_ERROR


def parse_source(arquivo: Path, max_errors: int) -> tuple[Program | None, list[CliteError]]:
    """Lê e analisa uma fonte, devolvendo AST ou diagnósticos sem saída parcial."""
    source = read_source(arquivo)
    if source is None:
        return None, []
    parser = Parser(source, max_errors=max_errors)
    try:
        return parser.parse_program(), []
    except ParserError:
        return None, list(parser.errors)
    except LexicalError as error:
        return None, [*parser.errors, error]


def run_parse(arquivo: Path, max_errors: int, as_json: bool) -> int:
    program, errors = parse_source(arquivo, max_errors)
    if errors:
        return report_json_errors(errors) if as_json else report_errors(errors)
    if program is None:
        return EXIT_USAGE_ERROR
    if as_json:
        print(json.dumps(to_dict(program), ensure_ascii=False, sort_keys=True))
    else:
        print(to_text(program))
    return EXIT_OK


def run_check(arquivo: Path, max_errors: int, as_json: bool) -> int:
    program, errors = parse_source(arquivo, max_errors)
    if errors:
        return report_json_errors(errors) if as_json else report_errors(errors)
    if program is None:
        return EXIT_USAGE_ERROR
    semantic_errors = check_program(program)
    if semantic_errors:
        return report_json_errors(semantic_errors) if as_json else report_errors(semantic_errors)
    if as_json:
        print(json.dumps({"ok": True, "errors": []}, ensure_ascii=False, sort_keys=True))
    return EXIT_OK


# ============================================================================================= #
# Execucao do subcomando tokens
# run_tokens() --> Le o arquivo e exibe os tokens reconhecidos pelo lexer.
# ============================================================================================= #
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

    Devolve ``EXIT_OK`` quando a sintaxe está correta, permitindo seguir
    para a execução de ``run`` ou o aviso dos comandos ainda pendentes.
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


# ================================================= #
# Ticket 017 - Exibicao do estado final
# ================================================= #
# mostrar_estado() --> Percorre as variaveis do
# programa e mostra seus tipos e valores.
# ================================================= #
# snapshot() --> Devolve uma copia do estado.
# type_of() --> Identifica o tipo da variavel.
# Undef --> Indica uma variavel sem valor definido.
# state.snapshot() --> Recupera uma cópia dos valores das variáveis armazenadas no estado
# bindings.items() --> 	Obtém pares de nome e valor do dicionário
# sorted() --> Ordena esses pares alfabeticamente pelo nome
# type_of(value) --> Identifica o tipo CLite da variável, como int ou bool
# isinstance(value, Undef) --> Verifica se a variável está sem valor definido
# str() --> Converte um valor para texto
# .lower() --> Converte True/False para true/false
# print() --> Exibe a variável no terminal

# ================================================= #


def mostrar_estado(state: State) -> None:
    bindings = state.snapshot()

    for name, value in sorted(bindings.items()):
        variable_type = type_of(value)

        # ================================================= #
        # Ticket 017 - Formatacao dos valores
        #
        # Undef --> Variavel ainda nao inicializada.
        # BoolValue --> Booleano exibido como true/false.
        # Valores com atributo value --> Tipos primitivos.
        # Outros valores --> Representacao textual.
        #
        # Esta abordagem mantem compatibilidade com
        # futuras representacoes de arrays.
        # ================================================= #

        if isinstance(value, Undef):
            formatted_value = "undef"
        elif isinstance(value, BoolValue):
            formatted_value = str(value.value).lower()
        elif hasattr(value, "value"):
            formatted_value = str(value.value)
        else:
            formatted_value = str(value)

        print(f"{name}: {variable_type} = {formatted_value}")


# ================================================= #
# Ticket 017 - Execucao de programas CLite pela CLI
# ================================================= #
# run_program() --> Executa um programa completo.
# ================================================= #
# O fluxo sera:
# 1. Ler o arquivo.
# 2. Construir a AST com o parser.
# 3. Verificar os erros semanticos.
# 4. Executar o programa.
# 5. Exibir o estado final, quando solicitado.
# ================================================= #


def run_program(arquivo: Path, dump_state: bool = False) -> int:
    # =========================================================== #
    # read_text() --> Le o conteudo do arquivo CLite.
    # Se não houver leitura , a CLI retorna erro
    # o codigo lá "EXIT_USAGE_ERROR"
    # =========================================================== #
    try:
        source = arquivo.read_text(encoding="utf-8")
    except (OSError, UnicodeDecodeError):
        print(f"erro: não foi possível ler o arquivo: {arquivo}", file=sys.stderr)
        return EXIT_USAGE_ERROR
    # =========================================================== #
    # Parser --> Transforma o codigo-fonte em uma AST
    # (Arvore Sintatica Abstrata).
    # O parser utiliza o lexer interno.
    # =========================================================== #
    # Se houve problemas ou erros lexicos ou sintatico, o programa não será executado.
    # =========================================================== #
    try:
        program = Parser(source).parse_program()
    except (LexicalError, ParserError) as error:
        print(error, file=sys.stderr)
        return EXIT_PROGRAM_ERROR
    # =========================================================== #
    # check_program() --> Realiza a analise semantica.
    # O checker devolve uma lista de erros.
    # =========================================================== #
    # Se essa lista nao estiver vazia, o programa
    # nao podera ser executado.
    # semantic_error --> Representa cada erro encontrado.
    # =========================================================== #

    errors = check_program(program)

    if errors:
        for semantic_error in errors:
            print(semantic_error, file=sys.stderr)

        return EXIT_PROGRAM_ERROR
    # =========================================================== #
    # Evaluator --> Executa os comandos da AST.
    # run() --> Devolve o estado final das variaveis.
    # =========================================================== #
    # RuntimeCliteError --> Representa erros que
    # acontecem durante a execucao do programa.
    # =========================================================== #
    try:
        state = Evaluator().run(program)
    except RuntimeCliteError as error:
        print(error, file=sys.stderr)
        return EXIT_PROGRAM_ERROR

    # ================================================= #
    # dump_state --> Indica se o usuario solicitou
    # a exibicao do estado final das variaveis.
    # ================================================= #
    if dump_state:
        mostrar_estado(state)

    return EXIT_OK


# ============================================================================================= #
# A função funciona como um distribuidor de comandos, também chamado de dispatcher.
# Ela identifica o comando solicitado pelo usuário e chama a função responsável.
# se for executado: uv run clite tokens exemplo.clite
# vai ser chamado: run_tokens(args.arquivo)
# ============================================================================================= #
def executar_comando(args: argparse.Namespace) -> int:
    """Executa o comando; qualquer erro de programa vira linha única, sem trace."""
    try:
        return despachar_comando(args)
    except CliteError as error:
        return report_errors([error])


def despachar_comando(args: argparse.Namespace) -> int:
    if args.comando == "tokens":
        return run_tokens(args.arquivo)
    if args.comando == "parse":
        return run_parse(args.arquivo, args.max_errors, args.json)
    if args.comando == "check":
        return run_check(args.arquivo, args.max_errors, args.json)
    status = run_syntax(args.arquivo, args.max_errors)
    if status != EXIT_OK:
        return status
    # ================================================= #
    # Mas por que estamos retornando 2 --> Porque o ticket 004 define que, enquanto os comandos não estiverem implementados, a CLI deverá
    # apresentar: E9000 não implementado, E devolver o código de saída 2.
    # ================================================= #
    if args.comando == "run":
        return run_program(args.arquivo, dump_state=args.dump_state)

    print("E9000 não implementado", file=sys.stderr)
    return EXIT_USAGE_ERROR
