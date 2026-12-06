"""Testes da checagem de tipos de comandos e programa (ticket 014).

Cobrem as regras A.3-A.4: atribuição assimétrica, condição booleana, bloco,
programa completo, declaração duplicada e nome não declarado.
"""

from clite.parser.parser import Parser
from clite.semantic.checker import ProgramChecker
from clite.symbols import SemanticError

EXPECTED_ONE = 1
EXPECTED_TWO = 2
EXPECTED_LINE = 1
EXPECTED_ASSIGN_COLUMN = 25
EXPECTED_FLOAT_ASSIGN_COLUMN = 27
EXPECTED_CONDITION_COLUMN = 18
UNDECLARED_LINE = 2
UNDECLARED_COLUMN = 3


def _check(source: str) -> list[SemanticError]:
    program = Parser(source).parse_program()
    return ProgramChecker().check_program(program)


def _codes(errors: list[SemanticError]) -> list[str]:
    return [error.code for error in errors]


def test_atribuicao_float_aceita_int() -> None:
    """A.4.2(c): float recebe int sem conversão explícita."""
    assert _check("int main() { float valor; valor = 1; }") == []


def test_atribuicao_float_aceita_float() -> None:
    """A.4.2(e): float recebe float."""
    assert _check("int main() { float valor; valor = 1.5; }") == []


def test_atribuicao_float_rejeita_bool() -> None:
    """docs/06 §3: float não recebe bool (E3003 na posição da atribuição)."""
    errors = _check("int main() { float valor; valor = true; }")

    assert _codes(errors) == ["E3003"]
    assert errors[0].line == EXPECTED_LINE
    assert errors[0].column == EXPECTED_FLOAT_ASSIGN_COLUMN


def test_atribuicao_int_rejeita_float() -> None:
    """A.4.2(e): int não recebe float sem cast."""
    errors = _check("int main() { int valor; valor = 2.5; }")

    assert len(errors) == EXPECTED_ONE
    assert errors[0].code == "E3003"
    assert errors[0].line == EXPECTED_LINE
    assert errors[0].column == EXPECTED_ASSIGN_COLUMN


def test_atribuicao_int_aceita_char() -> None:
    """A.4.2(d): int recebe char."""
    assert _check("int main() { char letra; int codigo; codigo = letra; }") == []


def test_atribuicao_char_rejeita_int() -> None:
    """A.4.2(e): char não recebe int sem cast."""
    errors = _check("int main() { char letra; letra = 65; }")

    assert len(errors) == EXPECTED_ONE
    assert errors[0].code == "E3003"


def test_atribuicao_array_usa_tipo_do_elemento() -> None:
    """Alvo de array usa o tipo do elemento, não o tipo do array."""
    errors = _check("int main() { float valores[3]; int destino; destino = valores[0]; }")

    assert len(errors) == EXPECTED_ONE
    assert errors[0].code == "E3003"


def test_if_rejeita_condicao_int() -> None:
    """A.4.3: condição de if precisa ser bool."""
    errors = _check("int main() { if (1) { ; } }")

    assert len(errors) == EXPECTED_ONE
    assert errors[0].code == "E3005"
    assert errors[0].line == EXPECTED_LINE
    assert errors[0].column == EXPECTED_CONDITION_COLUMN


def test_while_rejeita_condicao_float() -> None:
    """A.4.4: condição de while precisa ser bool."""
    errors = _check("int main() { while (1.0) { ; } }")

    assert len(errors) == EXPECTED_ONE
    assert errors[0].code == "E3005"


def test_if_aceita_condicao_bool() -> None:
    """Condição bool é válida em if."""
    source = "int main() { bool pronto; pronto = true; if (pronto) { ; } }"
    assert _check(source) == []


def test_if_checa_ramo_else() -> None:
    """O ramo else também é checado quando o teste é bool."""
    source = "int main() { int valor; if (true) { valor = 1; } else { valor = 2.5; } }"
    errors = _check(source)

    assert len(errors) == EXPECTED_ONE
    assert errors[0].code == "E3003"


def test_bloco_agrega_erros() -> None:
    """Bloco não para no primeiro erro: condição e atribuição são reportadas."""
    errors = _check("int main() { int valor; if (1) { valor = 2.5; } }")

    assert len(errors) == EXPECTED_TWO
    assert _codes(errors) == ["E3005", "E3003"]


def test_programa_agrega_erros() -> None:
    """Programa percorre todos os comandos e acumula diagnósticos independentes."""
    source = "int main() { int valor; if (1) { ; } valor = 2.5; }"
    errors = _check(source)

    assert len(errors) == EXPECTED_TWO
    assert _codes(errors) == ["E3005", "E3003"]


def test_programa_valido_sem_erros() -> None:
    """Programa completo com declaração mista, array, if/while e bool é válido."""
    source = """
    int main() {
        int a, b[3];
        bool ok;
        a = 1;
        b[0] = a + 1;
        ok = a < b[0];
        while (ok) { a = a + 1; }
    }
    """
    assert _check(source) == []


def test_duplicidade_declaracao() -> None:
    """A.2: nomes declarados são únicos, mesmo com tipos diferentes."""
    errors = _check("int main() { int valor; float valor; }")

    assert len(errors) == EXPECTED_ONE
    assert errors[0].code == "E3002"


def test_atribuicao_nao_declarada() -> None:
    """A.1: alvo de atribuição precisa estar declarado."""
    errors = _check("int main() { inexistente = 1; }")

    assert len(errors) == EXPECTED_ONE
    assert errors[0].code == "E3001"


def test_atribuicao_nao_declarada_informa_posicao_e_mensagem() -> None:
    errors = _check("int main() {\n  ausente = 1;\n}")

    assert len(errors) == EXPECTED_ONE
    assert (errors[0].code, errors[0].line, errors[0].column) == (
        "E3001",
        UNDECLARED_LINE,
        UNDECLARED_COLUMN,
    )
    assert "variável 'ausente' não declarada" in str(errors[0])
