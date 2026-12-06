# Dados e resultados — #20
Objetivo: descrever o par de entrada e resultado esperado.
Conceito: o .out é um oráculo independente, escrito conforme a linguagem.

| Entidade | Conteúdo e regra |
| --- | --- |
| Caso | .clite e .out de mesmo nome-base; descoberta ordenada |
| Execução | Código, stdout e stderr do processo; no máximo 5 segundos |
| Aprovação | Código 0, stderr vazio e stdout igual ao .out; só CRLF vira LF |
| Falha | Nome e motivo: entrada ausente, timeout, diagnóstico ou divergência |

Aceite: caso incompleto e diretório vazio nunca aprovam; timeout não impede o caso seguinte.
Fora de escopo: persistência, AST ou códigos E novos.
Risco: oráculo circular; escrever expectativas à mão conforme docs/01 e D-04/D-23.
Referências: FR-001–FR-008 e docs/06 §5.
