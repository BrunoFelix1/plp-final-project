"""O harness deve detectar defeitos, não apenas executar sem exceção (#20)."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest

Verify = Callable[[Path], None]
Discover = Callable[[Path], tuple[Path, ...]]
SAMPLE_PROGRAM = "int main() { print(1); print(2); }"
EXPECTED_OUTPUT = b"1\n2\n"
INVALID_EXIT_CODE = 2
RUNTIME_PROGRAM = "int main() { int x; x = 1 / 0; }"
RUNTIME_POSITION = "linha 1, coluna 27"


def _case(
    directory: Path,
    source: str = SAMPLE_PROGRAM,
    expected: bytes = EXPECTED_OUTPUT,
    name: str = "programa",
) -> Path:
    program = directory / f"{name}.clite"
    program.write_text(source, encoding="utf-8")
    program.with_suffix(".out").write_bytes(expected)
    return program


@pytest.mark.parametrize("expected", [EXPECTED_OUTPUT, b"1\r\n2\r\n"])
def test_aceita_saida_multilinha_e_crlf(
    verify_conformance: Verify, tmp_path: Path, expected: bytes
) -> None:
    verify_conformance(_case(tmp_path, expected=expected))


@pytest.mark.parametrize(
    "expected", [b"9\n2\n", b"1\n2", b"1\n2\n\n", b" 1\n2\n", b"1 \n2\n", b"1\r2\r"]
)
def test_rejeita_saida_divergente_sem_apagar_conteudo(
    verify_conformance: Verify, tmp_path: Path, expected: bytes
) -> None:
    program = _case(tmp_path, expected=expected)
    with pytest.raises(AssertionError, match=r"programa\.clite"):
        verify_conformance(program)


def test_rejeita_out_ausente(verify_conformance: Verify, tmp_path: Path) -> None:
    program = _case(tmp_path)
    program.with_suffix(".out").unlink()
    with pytest.raises(AssertionError, match=r"programa\.out"):
        verify_conformance(program)


def test_descoberta_rejeita_diretorio_vazio(discover_conformance: Discover, tmp_path: Path) -> None:
    with pytest.raises(AssertionError, match="nenhum programa"):
        discover_conformance(tmp_path)


def test_descoberta_rejeita_out_ausente(discover_conformance: Discover, tmp_path: Path) -> None:
    program = _case(tmp_path)
    program.with_suffix(".out").unlink()
    with pytest.raises(AssertionError, match=r"programa\.out"):
        discover_conformance(tmp_path)


def test_descoberta_ordena_programas(discover_conformance: Discover, tmp_path: Path) -> None:
    last = _case(tmp_path, name="zeta")
    first = _case(tmp_path, name="alfa")
    assert discover_conformance(tmp_path) == (first, last)


@pytest.mark.parametrize(
    ("source", "error_code"),
    [
        ("int main() { @ }", "E1001"),
        ("int main() { print(1) }", "E2001"),
        ("int main() { print(x); }", "E3001"),
        (RUNTIME_PROGRAM, "E4002"),
    ],
)
def test_rejeita_erro_real_mesmo_com_stdout_esperado(
    verify_conformance: Verify, tmp_path: Path, source: str, error_code: str
) -> None:
    program = _case(tmp_path, source=source, expected=b"")
    with pytest.raises(AssertionError) as failure:
        verify_conformance(program)
    assert program.name in str(failure.value)
    assert error_code in str(failure.value)
    if source == RUNTIME_PROGRAM:
        assert RUNTIME_POSITION in str(failure.value)


@pytest.mark.parametrize(
    ("exit_code", "stderr"), [(0, b"diagnostico inesperado"), (INVALID_EXIT_CODE, b"")]
)
def test_rejeita_status_ou_stderr_mesmo_com_stdout_correto(
    verify_conformance: Verify,
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
    exit_code: int,
    stderr: bytes,
) -> None:
    def completed(*args: object, **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        return subprocess.CompletedProcess([], exit_code, EXPECTED_OUTPUT, stderr)

    monkeypatch.setattr(subprocess, "run", completed)
    with pytest.raises(AssertionError, match=r"programa\.clite"):
        verify_conformance(_case(tmp_path))


def test_estado_independente_entre_programas(verify_conformance: Verify, tmp_path: Path) -> None:
    first = _case(tmp_path, "int main() { int x; x = 1; print(x); }", b"1\n", "primeiro")
    second = _case(tmp_path, "int main() { int x; print(x); }", b"", "segundo")
    verify_conformance(first)
    with pytest.raises(AssertionError, match="E4001"):
        verify_conformance(second)


def test_executa_checkout_atual_mesmo_com_pythonpath_externo(
    verify_conformance: Verify, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    foreign = tmp_path / "externo"
    package = foreign / "clite"
    package.mkdir(parents=True)
    (package / "__init__.py").write_text("", encoding="utf-8")
    (package / "__main__.py").write_text(
        "raise RuntimeError('checkout incorreto')\n", encoding="utf-8"
    )
    monkeypatch.setenv("PYTHONPATH", str(foreign))
    verify_conformance(_case(tmp_path))


def test_timeout_real_nao_impede_programa_seguinte(
    verify_conformance: Verify, tmp_path: Path
) -> None:
    infinite = _case(tmp_path, "int main() { while (true) ; }", b"", "infinito")
    with pytest.raises(AssertionError, match=r"infinito\.clite.*excedeu 5 segundos"):
        verify_conformance(infinite)
    verify_conformance(_case(tmp_path))
