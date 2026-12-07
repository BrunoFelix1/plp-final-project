"""Exige cobertura de linhas e ramos dos caminhos críticos definidos no projeto."""

import json
import sys
from pathlib import Path

CRITICAL = {
    "src/clite/lexer/lexer.py": (
        "Lexer._scan_symbol",
        "Lexer._scan_word",
        "Lexer._scan_number",
        "Lexer._scan_char",
    ),
    "src/clite/parser/parser.py": (
        "Parser.parse_or",
        "Parser.parse_and",
        "Parser.parse_equality",
        "Parser.parse_relational",
        "Parser.parse_additive",
        "Parser.parse_multiplicative",
        "Parser.parse_unary",
    ),
    "src/clite/semantic/checker.py": (
        "TypeChecker._check_arithmetic",
        "TypeChecker._check_integer_operator",
        "TypeChecker._check_relational",
        "TypeChecker._check_logical",
        "TypeChecker._check_unary",
        "TypeChecker._check_convert",
    ),
    "src/clite/interpreter/evaluator.py": (
        "Evaluator._logical",
        "Evaluator._element_index",
        "_widen",
    ),
    "src/clite/interpreter/formatting.py": ("format_value",),
    "src/clite/symbols.py": ("ClassTable.dynamic_method",),
}


def main() -> None:
    report = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    files = {name.replace("\\", "/"): value for name, value in report["files"].items()}
    missing = []
    for filename, functions in CRITICAL.items():
        for function in functions:
            data = files.get(filename, {}).get("functions", {}).get(function)
            if data is None or data["missing_lines"] or data["missing_branches"]:
                missing.append(f"{filename}: {function}")
    if missing:
        raise SystemExit("Cobertura crítica incompleta:\n" + "\n".join(missing))
    print("Cobertura integral dos caminhos críticos: linhas e ramos verificados.")


if __name__ == "__main__":
    main()
