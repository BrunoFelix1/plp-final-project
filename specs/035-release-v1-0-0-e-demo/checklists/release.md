# Checklist de qualidade: release v1.0.0

**Ticket:** `chore: 035`  
**Objetivo:** confirmar rastreabilidade sem publicar release prematuramente.

## Artefatos

- [X] CHK001 versão `1.0.0` aparece no metadado e no pacote.
- [X] CHK002 changelog cobre núcleo, OO, documentação e verificação.
- [X] CHK003 demo cobre `examples/`, inclusive `examples/oo`.
- [X] CHK004 `docs/01` está identificado como gramática congelada.
- [X] CHK005 manual/tutorial não contradizem comandos e escopo atuais.

## Verificação

- [X] CHK006 `make check` passa.
- [X] CHK007 `make magic` passa.
- [X] CHK008 `git diff --check` passa.
- [X] CHK009 conformance e todos os exemplos válidos passam.
- [X] CHK010 tag/release ficam documentadas para execução após merge.
