"""Instala o wheel sem dependências e valida a CLI fora do checkout."""

from __future__ import annotations

import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
COMMAND_TIMEOUT_SECONDS = 30
EXPECTED_VERSION = "clite 1.0.0\n"
EXAMPLES = {
    "examples/nucleo/ola.clite": "15\n",
    "examples/oo/construtores.clite": "4\n",
    "examples/oo/heranca_campos.clite": "15\n15\n",
    "examples/oo/override.clite": "1\n1\n4\n",
    "examples/oo/polimorfismo.clite": "1\n2\n0\n",
    "tests/conformance/recursao.clite": "120\n",
    "tests/conformance/escopos_arrays_oo.clite": "5.0\nCalculadora{ valores=[1, undef] }\n",
    "tests/conformance/chamadas_oo.clite": "8\n",
}


def execute(arguments: list[str], cwd: Path, environment: dict[str, str]) -> str:
    result = subprocess.run(
        arguments,
        cwd=cwd,
        env=environment,
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=COMMAND_TIMEOUT_SECONDS,
        check=False,
    )
    assert result.returncode == 0, (arguments, result.stdout, result.stderr)
    assert not result.stderr, (arguments, result.stderr)
    return result.stdout


def main() -> None:
    wheels = tuple((ROOT / "dist").glob("*.whl"))
    assert len(wheels) == 1, "construa exatamente um wheel antes da verificação"
    environment = os.environ.copy()
    environment.pop("PYTHONPATH", None)
    environment["PYTHONIOENCODING"] = "utf-8"
    with tempfile.TemporaryDirectory(prefix="clite-release-") as temporary:
        outside = Path(temporary)
        virtualenv = outside / "environment"
        subprocess.run(["uv", "venv", "--python", sys.executable, str(virtualenv)], check=True)
        python = virtualenv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        subprocess.run(
            ["uv", "pip", "install", "--python", str(python), "--no-deps", str(wheels[0])],
            check=True,
        )
        command = [str(python), "-m", "clite"]
        assert execute([*command, "--version"], outside, environment) == EXPECTED_VERSION
        sample = str(ROOT / "examples/oo/polimorfismo.clite")
        parsed = json.loads(execute([*command, "parse", sample, "--json"], outside, environment))
        assert parsed["type"] == "Program"
        assert [item["name"] for item in parsed["classes"]] == ["Forma", "Quadrado", "Circulo"]
        checked = json.loads(execute([*command, "check", sample, "--json"], outside, environment))
        assert checked == {"ok": True, "errors": []}
        tokens = execute([*command, "tokens", sample], outside, environment)
        assert "CLASS class" in tokens and "EXTENDS extends" in tokens
        for relative, expected in EXAMPLES.items():
            assert (
                execute([*command, "run", str(ROOT / relative)], outside, environment) == expected
            )
    print("Wheel instalado sem dependências; CLI e oito programas conferidos fora do checkout.")


if __name__ == "__main__":
    main()
