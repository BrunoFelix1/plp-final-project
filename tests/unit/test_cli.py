# ================================================= #
# Imports
# ================================================= #
from pathlib import Path

from clite.__main__ import main
from clite.cli import EXIT_OK, EXIT_USAGE_ERROR

# ================================================= #
# Teste dos subcomandos
# ================================================= #


def test_comandos_reconhecidos(capsys) -> None:
    for comando in ("tokens", "parse", "check", "run"):
        resultado = main([comando, "inexistente.clite"])

        assert resultado == EXIT_USAGE_ERROR

    saida = capsys.readouterr()
    assert "arquivo não encontrado" in saida.err


# ================================================= #
# Teste de arquivo inexistente
# ================================================= #
def test_arquivo_inexistente(tmp_path: Path, capsys) -> None:
    arquivo = tmp_path / "inexistente.clite"

    resultado = main(["tokens", str(arquivo)])

    saida = capsys.readouterr()

    assert resultado == EXIT_USAGE_ERROR
    assert "arquivo não encontrado" in saida.err


# ================================================= #
# Teste do comando parse
# ================================================= #


def test_parse_exibe_programa(tmp_path: Path, capsys) -> None:
    arquivo = tmp_path / "programa.clite"
    arquivo.write_text("int main() {}", encoding="utf-8")

    resultado = main(["parse", str(arquivo)])

    saida = capsys.readouterr()

    assert resultado == EXIT_OK
    assert "Program" in saida.out
    assert saida.err == ""
