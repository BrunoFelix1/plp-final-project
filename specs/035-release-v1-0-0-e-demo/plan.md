# Plano: release v1.0.0 e demonstração

**Ticket:** `chore: 035` · **critério:** artefatos locais prontos, sem release
publicada em branch não mesclada.

| Frente | Alteração | Verificação |
|---|---|---|
| Versão | `pyproject.toml`, `clite.__version__` e opção global da CLI | `uv run clite --version` |
| Rastreamento | `CHANGELOG.md` com v1, OO e procedimento pós-merge | revisão textual |
| Documentação | `docs/demo.md`, congelamento de `docs/01`, correções no manual/tutorial | executar roteiro e exemplos |
| SDD | spec, checklist, tasks e converge nesta pasta | artefatos ≤ uma página |
| Integração | preservar cherry-picks #24 e #34 sobre #32 | diff e suíte completa |

## Decisões

- A versão 1.0.0 identifica o conjunto implementado nesta linha, incluindo a
  extensão OO já coberta por `docs/01` e `examples/oo`.
- A tag e a release são ações pós-merge documentadas no roteiro, não executadas
  nesta branch.
- Exemplos lexicais explicitamente inválidos serão validados como casos de erro;
  os demais devem aceitar `check` e `run`.

## Riscos

- Um texto legado pode descrever OO como futuro; atualizar somente as frases
  contraditórias.
- A opção global da CLI deve continuar compatível com os subcomandos existentes.
