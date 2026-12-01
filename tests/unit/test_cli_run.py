"""Testes do comando run da CLI (ticket 017)."""

from pathlib import Path

import pytest

from clite.cli import EXIT_OK, EXIT_PROGRAM_ERROR, criar_parser, executar_comando


# ================================================= #
# Ticket 017 - Funcao auxiliar dos testes
#
# tmp_path --> Diretorio temporario criado pelo pytest.
# source --> Codigo-fonte CLite utilizado no teste.
# capsys --> Captura as saidas stdout e stderr.
#
# A funcao cria um arquivo temporario, executa a CLI
# e devolve o codigo de saida e as mensagens.
# ================================================= #
def executar_clite(
    tmp_path: Path,
    capsys: pytest.CaptureFixture[str],
    source: str,
    dump_state: bool = False,
) -> tuple[int, str, str]:
    arquivo = tmp_path / "programa.clite"
    arquivo.write_text(source, encoding="utf-8")

    argumentos = ["run", str(arquivo)]

    if dump_state:
        argumentos.append("--dump-state")

    args = criar_parser().parse_args(argumentos)
    codigo = executar_comando(args)
    saida = capsys.readouterr()

    return codigo, saida.out, saida.err


# ================================================= #
# Teste 01 - Executar programa com Print
#
# Verifica se a CLI executa um programa valido e
# apresenta o valor calculado pela instrucao print.
# ================================================= #
def test_run_imprime_valor(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = """
int main() {
    int numero;
    numero = 15;
    print(numero);
}
"""
    codigo, stdout, stderr = executar_clite(tmp_path, capsys, source)

    assert codigo == EXIT_OK
    assert stdout == "15\n"
    assert stderr == ""


# ================================================= #
# Teste 02 - Exibir o estado final das variaveis
#
# Verifica se --dump-state apresenta nome, tipo
# e valor das variaveis depois da execucao.
# ================================================= #
def test_run_dump_state(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = """
int main() {
    int numero;
    numero = 15;
    print(numero);
}
"""
    codigo, stdout, stderr = executar_clite(tmp_path, capsys, source, dump_state=True)

    assert codigo == EXIT_OK
    assert stdout == "15\nnumero: int = 15\n"
    assert stderr == ""


# ================================================= #
# Teste 03 - Erro semantico impede a execucao
#
# Uma variavel int nao pode receber um valor bool.
# A CLI deve retornar EXIT_PROGRAM_ERROR.
# ================================================= #
def test_run_erro_de_tipo(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = """
int main() {
    int numero;
    numero = true;
    print(numero);
}
"""
    codigo, stdout, stderr = executar_clite(tmp_path, capsys, source)

    assert codigo == EXIT_PROGRAM_ERROR
    assert stdout == ""
    assert "E3003" in stderr


# ================================================= #
# Teste 04 - Erro em tempo de execucao
#
# A divisao por zero deve interromper a execucao.
# ================================================= #
def test_run_divisao_por_zero(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = """
int main() {
    int numero;
    numero = 10 / 0;
    print(numero);
}
"""
    codigo, stdout, stderr = executar_clite(tmp_path, capsys, source)

    assert codigo == EXIT_PROGRAM_ERROR
    assert stdout == ""
    assert "E4002" in stderr


# ================================================= #
# Teste 05 - Variavel sem valor definido
#
# Verifica a representacao de Undef no dump-state.
# ================================================= #
def test_run_dump_state_undef(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = """
int main() {
    int numero;
}
"""
    codigo, stdout, stderr = executar_clite(tmp_path, capsys, source, dump_state=True)

    assert codigo == EXIT_OK
    assert stdout == "numero: int = undef\n"
    assert stderr == ""


# ================================================= #
# Teste 06 - Impressao de booleanos
#
# CLite representa valores booleanos como true/false,
# em letras minusculas.
# ================================================= #
def test_run_print_bool(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = """
int main() {
    bool ativo;
    ativo = true;
    print(ativo);
}
"""
    codigo, stdout, stderr = executar_clite(tmp_path, capsys, source)

    assert codigo == EXIT_OK
    assert stdout == "true\n"
    assert stderr == ""


# ================================================= #
# Ticket 017 - Print utilizado como expressao
#
# DECISAO ARQUITETURAL:
# O parser constroi PrintExpression para permitir
# que o checker identifique o uso semanticamente
# invalido de print como expressao.
#
# O programa deve ser interrompido antes da execucao.
# A CLI deve retornar EXIT_PROGRAM_ERROR (codigo 1).
# ================================================= #


def test_run_print_como_expressao(tmp_path: Path, capsys: pytest.CaptureFixture[str]) -> None:
    source = """
int main() {
    int numero;
    print(10);
    numero = print(15);
}
"""

    codigo, stdout, stderr = executar_clite(tmp_path, capsys, source)

    assert codigo == EXIT_PROGRAM_ERROR
    assert codigo == 1
    assert stdout == ""
    assert "E3010" in stderr
    assert "print é uma instrução" in stderr
