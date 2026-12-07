"""Guarda mínima contra testes que só comprovam sucesso vazio."""

import subprocess
from collections.abc import Callable
from pathlib import Path

import pytest


def test_conformance_rejeita_execucao_vazia(
    verify_conformance: Callable[[Path], None], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    program = tmp_path / "observavel.clite"
    program.write_text("int main() { print(7); }", encoding="utf-8")
    program.with_suffix(".out").write_bytes(b"7\n")

    def empty(*args: object, **kwargs: object) -> subprocess.CompletedProcess[bytes]:
        return subprocess.CompletedProcess([], 0, b"", b"")

    monkeypatch.setattr(subprocess, "run", empty)
    with pytest.raises(AssertionError, match="saída divergente"):
        verify_conformance(program)
