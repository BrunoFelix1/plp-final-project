# Research: recuperação de erros (ticket 019)

| Decisão | Justificativa | Alternativas descartadas |
| --- | --- | --- |
| **Modo pânico** com pontos de sincronização `;`, `}`, EOF e início de comando (Compiladores §4.4) | simples, previsível, cabe em descendente recursivo escrito à mão | produções de erro na gramática (poluem `docs/01`); inserção de token (`;` fantasma) esconde o defeito |
| Unidades recuperáveis: **declaração** e **comando** | granularidade que o usuário reconhece; cabeçalho `int main() {` é fatal | recuperar dentro de expressão (muitos erros em cascata) |
| Sincronização de declaração para em `;` (sem parar em início de comando) | evita o cascata `int x y;` → erro em `y` | parar em qualquer início de comando |
| `parser.errors` acumula; `parse_program()` levanta o 1º erro | testes e chamadores atuais continuam valendo; CLI lê a lista inteira | devolver `(Program, erros)` quebraria 16+ testes do parser |
| Progresso ≥1 token por recuperação | garante terminação (cada volta consome token ou chega ao limite) | contador de iterações (número mágico) |
| Duplicata `(código, linha, coluna)` não conta | erro no EOF aparece como comando inesperado e como `}` ausente | relatar ambos |
| Erro léxico na recuperação aborta e propaga | lexer não se recupera (docs/03 §5) | recuperação léxica (fora de escopo) |

Conceito: no modo pânico o parser troca *completude* por *continuidade*: o AST
parcial é descartado, só os diagnósticos importam.
