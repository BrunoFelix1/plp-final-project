"""Harness de conformidade: CLI isolada, saída exata e prazo por programa (#20)."""

import os
import subprocess
import sys
from collections.abc import Callable
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parents[1]
CONFORMANCE_ROOT = REPO_ROOT / "tests" / "conformance"
PROGRAM_TIMEOUT_SECONDS = 5
MIN_CONFORMANCE_PROGRAMS = 10


def _expected_path(program: Path) -> Path:
    expected = program.with_suffix(".out")
    assert expected.is_file(), f"{program.name}: saída esperada ausente: {expected}"
    return expected


def _discover(directory: Path) -> tuple[Path, ...]:
    programs = tuple(sorted(directory.glob("*.clite")))
    assert programs, f"{directory}: nenhum programa de conformidade"
    for program in programs:
        _expected_path(program)
    return programs


def _environment() -> dict[str, str]:
    environment = os.environ.copy()
    environment["PYTHONPATH"] = str(REPO_ROOT / "src")
    environment["PYTHONIOENCODING"] = "utf-8"
    return environment


def _execute(program: Path) -> subprocess.CompletedProcess[bytes]:
    try:
        return subprocess.run(
            [sys.executable, "-m", "clite", "run", str(program.resolve())],
            cwd=REPO_ROOT,
            env=_environment(),
            capture_output=True,
            timeout=PROGRAM_TIMEOUT_SECONDS,
            check=False,
        )
    except subprocess.TimeoutExpired as error:
        message = f"{program.name}: excedeu {PROGRAM_TIMEOUT_SECONDS} segundos"
        raise AssertionError(message) from error


def _normalize(output: bytes) -> str:
    return output.decode("utf-8").replace("\r\n", "\n")


def _verify(program: Path) -> None:
    expected = _normalize(_expected_path(program).read_bytes())
    result = _execute(program)
    stderr = _normalize(result.stderr)
    assert result.returncode == 0, f"{program.name}: saída {result.returncode}: {stderr}"
    assert not stderr, f"{program.name}: stderr inesperado: {stderr}"
    actual = _normalize(result.stdout)
    assert actual == expected, (
        f"{program.name}: saída divergente\nesperado: {expected!r}\nobtido: {actual!r}"
    )


def pytest_generate_tests(metafunc: pytest.Metafunc) -> None:
    if "conformance_program" not in metafunc.fixturenames:
        return
    programs = _discover(CONFORMANCE_ROOT)
    assert len(programs) >= MIN_CONFORMANCE_PROGRAMS, (
        f"{CONFORMANCE_ROOT}: mínimo de {MIN_CONFORMANCE_PROGRAMS} programas"
    )
    metafunc.parametrize("conformance_program", programs, ids=[path.stem for path in programs])


@pytest.fixture
def verify_conformance() -> Callable[[Path], None]:
    return _verify


@pytest.fixture
def discover_conformance() -> Callable[[Path], tuple[Path, ...]]:
    return _discover
