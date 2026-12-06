# Plano: despacho dinâmico

1. Reusar `ObjectValue.class_name` como tipo concreto e centralizar busca classe→ancestrais na `ClassTable`.
2. Fazer o evaluator chamar essa resolução dinâmica e distinguir receptor `undef` com E4101.
3. Escrever testes observáveis para override, herança, upcast e erro; atualizar §8.

**Verificação:** `uv run pytest tests/unit/interpreter/test_dispatch.py -q`, conformance, `make check`, `make magic`, `git diff --check`.
**Fora:** sem `super` e overload. **Riscos:** não perder identidade no upcast; não alterar checagem estática.
