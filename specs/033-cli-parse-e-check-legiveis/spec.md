# Especificação: CLI parse e check legíveis

**Ticket:** feat: 033 - cli-parse-e-check-legiveis  
**Objetivo:** tornar observáveis as fases sintática e semântica da v1 pela CLI,
sem executar o programa.

## Cenários e critérios

| Cenário | Resultado verificável |
| --- | --- |
| `clite parse programa.clite` válido | saída indentada contém tipos dos nós, nomes e valores relevantes; código 0 |
| `clite check programa.clite` válido | não executa nem imprime valores; código 0 |
| `clite check` com erro de tipos | lista código, linha, coluna e mensagem; código 1 |
| `parse`/`check --json` | stdout é JSON estável; erros têm campos estruturados |
| fonte léxico/sintaticamente inválido | diagnóstico sem traceback e código 1 |

## Requisitos funcionais

- RF1. `parse` deve analisar a fonte e exibir uma árvore legível da AST v1.
- RF2. `check` deve analisar tipos sem chamar o avaliador.
- RF3. `--json` deve produzir JSON válido para sucesso e falha, sem misturar
  diagnósticos no stdout.
- RF4. Erros devem manter o formato CLite (`E1xxx`–`E3xxx`, posição e mensagem).
- RF5. `tokens` e `run` permanecem compatíveis.

## Fora de escopo e premissas

- Sem execução, Graphviz, mudança de gramática ou suporte OO.
- O formato textual usa nomes das classes da AST e indentação determinística.
- JSON representa nós por `type` e campos recursivos; posições são preservadas.

## Referências

Ticket #33; `docs/01-linguagem-clite.md` §§2, 6 e 7; Compiladores §§2.5 e 6.1,
Apêndice A.5–A.7; Tucker e Noonan §2.5.2.
