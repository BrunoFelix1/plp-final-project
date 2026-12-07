"""Conformidade v1: programas reais precisam produzir o estado esperado."""

from collections.abc import Callable
from pathlib import Path

import pytest

PROGRAMS = Path(__file__).parent / "programs"


@pytest.mark.conformance
@pytest.mark.parametrize(
    "program_name", ["aritmetica.clite", "controle_fluxo.clite", "arrays.clite"]
)
def test_programa_valido_produz_estado_observavel(
    program_name: str, verify_conformance: Callable[[Path], None]
) -> None:
    verify_conformance(PROGRAMS / program_name)
