"""Programas completos como especificação executável da v1 (#20)."""

from collections.abc import Callable
from pathlib import Path

import pytest


@pytest.mark.conformance
def test_programa_conforme_saida_esperada(
    conformance_program: Path, verify_conformance: Callable[[Path], None]
) -> None:
    verify_conformance(conformance_program)
