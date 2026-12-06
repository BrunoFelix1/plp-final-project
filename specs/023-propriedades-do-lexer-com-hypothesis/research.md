# Research: Propriedades do lexer com Hypothesis

Objetivo: resolver as dúvidas do plano antes das tasks. Fontes: Hypothesis
6.170 (instalada), código atual, constituição e §5.6 do AGENTS.md.

| # | Decisão | Racional | Alternativas consideradas |
| --- | --- | --- | --- |
| R1 | Perfil Hypothesis no `tests/unit/lexer/conftest.py`: `settings.register_profile` + `load_profile` com `max_examples` e `deadline=None` | Ponto único de configuração; evita `@settings` repetido e flakiness de deadline em CI lento | Decorator por teste (repetitivo); pytest não tem seção hypothesis |
| R2 | `PROPERTY_EXAMPLES = 50` (constante nomeada no conftest) | 3×50 execuções cabem em < 5 s com folga; §5.6 proíbe literal solto | 100 default (mais lento, sem ganho para invariantes simples) |
| R3 | Estratégia de lexemes derivada de `OPERATORS`/`KEYWORDS` + geradores de literais (ident, int, float, char) | Tabelas são a fonte da verdade (ticket 007); não duplicar | Lista literal de lexemes no teste (duplica e apodrece) |
| R4 | ASCII: `st.characters(min_codepoint=32, max_codepoint=126)` | "ASCII imprimível" estrito, conforme o ticket | `string.printable` (inclui `\x0b`/`\x0c`, fora do escopo) |
| R5 | Comparar `tags(separador.join(lexemes))` entre variantes da mesma lista | Invariância exata; separador obrigatório evita fundação de lexemes adjacentes (`1`+`2` → `12`) | Concatenação compacta como baseline (vale só para pares não ambíguos) |
| R6 | Constantes/estratégias no conftest, importadas pelo teste | Único conftest do repo; import-mode prepend insere o diretório no `sys.path` | Duplicar constantes no teste (viola DRY) |
| R7 | Medição: `--durations=0` | Critério verificável direto do "Pronto quando" | `time` do shell (menos granular) |

Risco: R6 depende do import mode — verificar na implementação; se falhar,
manter só o perfil no conftest e mover constantes/estratégias para o teste.
