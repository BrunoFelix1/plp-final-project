# Feature Specification: Parser de programa, declarações e comandos

**Feature Branch**: `feat/011-parser-de-programa-declaracoes-e-comandos` · **Status**: Implementado
**Input**: ticket `feat: 011 - parser-de-programa-declaracoes-e-comandos` (issue #11) · depende de #9 e #10
**Nota**: spec escrita depois da implementação, para registrar o conceito e a verificação.

## Conceito (projeto acadêmico)

**Gramática LL(1) e o `else` pendente** (Tucker e Noonan §2.3.2 e §3.3.2;
Compiladores §4.4 e §4.8). O parser escolhe a produção olhando só o token
corrente: `;` é `Skip`, `{` é bloco, `IDENT` é atribuição, `if` e `while` têm
palavra própria. Em `if (a) if (b) x = 1; else x = 2;` a gramática é ambígua; o
parser a resolve de forma gulosa: `parse_if` consome o `else` logo após o
`then`, então o `else` fica com o `if` mais interno. Ponto e vírgula **termina**
comando simples; bloco acaba em `}` e não leva `;`.
**Por que importa**: a escolha do `else` muda o que o programa faz.
**Como verificar**: os testes inspecionam a árvore e o código do erro.

## Cenários e critérios de aceite

| # | Entrada | Resultado esperado | Teste |
| --- | --- | --- | --- |
| 1 | `int main() {}` | `Program` sem declarações nem comandos | `test_programa_minimo` |
| 2 | `int a, b[3]; float x;` | `VarDecl`, `ArrayDecl`, `VarDecl` | `test_declaracoes_mistas` |
| 3 | `a = 10; b[0] = a + 1;` | `Assign` com alvo `VarRef` e `ArrayRef` | `test_atribuicoes` |
| 4 | `if (a) if (b) x=1; else x=2;` | `else` no `if` interno; externo sem `else` | `test_else_pertence_ao_if_interno` |
| 5 | `if (a) { x = 1; } x = 2;` | bloco sem `;`; segue outro comando | `test_bloco_sem_ponto_e_virgula` |
| 6 | `;` e `while (a < 10) { ... }` | `Skip`; `While` com corpo `Block` | `test_comando_vazio`, `test_while_com_bloco` |
| 7 | exemplos de `docs/01` §3.1 | parseados, com a contagem certa de declarações e comandos | `test_exemplos_da_documentacao` |
| 8 | `;` ausente, `main(` sem `)`, `}` ausente, `v[x]` | `ParserError` `E2001` | `test_falta_ponto_e_virgula`, `test_programas_invalidos` |

## Requisitos

- **FR-001**: Cobrir `Programa`, `Declarações`, `Comandos`, `Bloco`, `Atribuição`, `ComandoSe` e `ComandoEnquanto` de `docs/01` §3.
- **FR-002**: Declarações vêm antes dos comandos; declaração depois de comando é erro. O tamanho do array é literal inteiro.
- **FR-003**: Sequências da AST (`Program.declarations`, `Program.commands`, `Block.commands`) MUST ser `tuple` (D-02, imutabilidade profunda).
- **FR-004**: Erro sintático MUST ser `ParserError` `E2001` com linha e coluna; o parser não valida tipos nem nomes.

## Verificação

```bash
uv run pytest tests/unit/parser/test_program.py -q
make check   # no Windows: ruff check, ruff format --check, mypy src, pytest
```

## Fora de escopo

1. Semântica, tabela de símbolos e execução.
2. Comando `print` e construções fora do núcleo (`docs/05`).
3. Comando de CLI para rodar o parser em arquivo `.clite`.

## Referências

`docs/01` §3 e §6 · `docs/05` D-02, D-06 · `docs/06` · issue #11
