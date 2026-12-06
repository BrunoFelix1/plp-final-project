# Decisões técnicas — #20
Objetivo: escolher isolamento e comparação sem dependências adicionais.
Conceito: observar a saída e conter a duração de programas completos.

| Decisão | Justificativa | Alternativa descartada |
| --- | --- | --- |
| Subprocesso pela CLI | Quatro fases, exit code e timeout real | Avaliador no pytest não contém laço infinito |
| Mesmo Python + src absoluto | Evita instalação ou checkout diferente | Executável do PATH pode apontar para outra pasta |
| Bytes UTF-8 | Preserva CR isolado; normaliza só CRLF | Modo texto também traduz CR isolado |
| Pares únicos em conformance | Evita duplicação de casos | Cópias em examples ficam inconsistentes |

Aceite: testes de comparação, isolamento e timeout real de 5 s.
Fora de escopo: arquitetura do interpretador e gramática.
Risco: importação incorreta; mitigação no ambiente explícito do subprocesso.
Referências: biblioteca padrão subprocess.run; docs/03 §7; docs/06 §5.
