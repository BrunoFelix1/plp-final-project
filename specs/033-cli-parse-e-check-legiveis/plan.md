# Plano: CLI parse e check legíveis

**Objetivo:** adicionar um serializador único da AST e integrar as duas fases à
CLI, mantendo o fluxo `lexer → parser → semantic`.

| Etapa | Decisão | Verificação |
| --- | --- | --- |
| Impressão | visitante recursivo em `ast/printer.py`; texto e JSON partem da mesma forma | testes de nós, arrays, comandos e literais |
| Parse | lê fonte, constrói `Program`, imprime AST; parser errors seguem diagnóstico existente | caso válido e inválido |
| Check | reutiliza `check_program`; nunca instancia `Evaluator` | caso válido, tipo inválido e teste de ausência de execução |
| Erros | helper converte `CliteError` para texto/JSON e retorna 1 | lexer, parser e semântico |
| CLI | `--json` por subcomando parse/check, antes/depois do arquivo aceitos por argparse | testes de entrada e saída |

**Riscos:** formato JSON deve ser determinístico; `parse` não deve vazar saída
parcial em erro; compatibilidade dos comandos existentes.

**Fora de escopo:** alterações de AST/gramática, OO e execução.

**Referências:** #33, docs/01 §§2/6/7, `src/clite/cli.py`, parser e checker.
