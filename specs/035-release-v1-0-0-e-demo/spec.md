# Especificação: release v1.0.0 e demonstração

**Ticket:** `chore: 035`  
**Objetivo:** ligar código, documentação, testes e roteiro a uma versão
reproduzível do CLite.

## Cenários verificáveis

| Cenário | Resultado esperado |
|---|---|
| Pessoa consulta a versão instalada | `uv run clite --version` informa `1.0.0`. |
| Pessoa lê o histórico | `CHANGELOG.md` separa núcleo v1 e extensão OO v2. |
| Pessoa acompanha a demo | `docs/demo.md` executa em menos de cinco minutos e cita saídas. |
| Pessoa confere a linguagem | `docs/01` descreve todas as produções aceitas pelos exemplos. |
| Pessoa repete a verificação | `make check`, `make magic`, conformance e validação de exemplos passam. |

## Requisitos funcionais

- RF1: a versão do projeto deve ser `1.0.0` no metadado Python e no pacote.
- RF2: a CLI deve expor a versão sem exigir um arquivo de entrada.
- RF3: o changelog deve registrar núcleo, OO, CLI, documentação e verificação.
- RF4: o roteiro deve cobrir exemplos léxicos, de núcleo e OO, com comandos e
  resultado esperado, além do procedimento pós-merge para tag/release.
- RF5: a gramática publicada deve ser identificada como congelada na release e
  conferida contra todos os exemplos válidos.

## Fora de escopo

- Publicar tag, GitHub Release ou pacote antes da aprovação e merge do PR.
- Publicar no PyPI ou automatizar versionamento.

## Riscos e referências

- Risco: documentação histórica contradizer o código; revisar manual/tutorial.
- Risco: exemplos de erro serem confundidos com demos válidas; classificá-los.
- Referências: Tucker e Noonan, Apêndice A; *Compiladores*, Apêndice A §A.9;
  `docs/01`, `docs/02` e `docs/06`.
