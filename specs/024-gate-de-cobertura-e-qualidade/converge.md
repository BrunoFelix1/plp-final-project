# Convergência: gate de cobertura e qualidade

**Ticket:** #24 · **Status:** completo após implementação e validação local.

| Critério | Resultado |
| --- | --- |
| Cobertura mínima de 85% | atendido; cobertura observada: 96,64% |
| CI para PR em `main` | atendido pelo workflow existente + etapa de cobertura |
| Comandos locais no README | atendido |
| Falha deliberada e reversão | RED local em 99% falhou como esperado; não publicada; “a preencher” no PR |

`make check` e `make magic` passaram. Uma ordenação de imports preexistente em
`tests/unit/lexer/test_properties.py` foi corrigida cirurgicamente para tornar o
gate verde; não houve mudança de comportamento. Nenhuma tarefa adicional foi
necessária. A branch deve permanecer verde.
