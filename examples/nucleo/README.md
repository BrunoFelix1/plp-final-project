# Executar e conferir a v1

Os exemplos e a suíte exercitam léxico, sintaxe, tipos e execução pela CLI:

```bash
uv run clite run examples/nucleo/ola.clite
uv run pytest -m conformance -q
uv run pytest tests/unit/test_conformance_harness.py -q
```

Os dez pares em `tests/conformance/` cobrem tipos primitivos, aritmética,
condicionais, laços, blocos, arrays, casts, comparações, curto-circuito e saída
com várias linhas. Cada `.out` especifica a saída observável de seu `.clite`.
Há um processo por caso, com limite de 5 segundos e comparação exata; somente
CRLF/LF são equivalentes. Exit diferente de zero ou stderr também falham.

Para adicionar um caso, escreva `nome.clite` e `nome.out` nesse diretório,
com o resultado esperado calculado pelas regras da linguagem, incluindo o
newline final. O caso aparece automaticamente na seleção `conformance` e na
suíte comum. Arquivo `.out` ausente e diretório vazio nunca aprovam.

Referências: `docs/01` §§3–8, D-04 (`print`), D-23 (`char`) e `docs/06` §5.
