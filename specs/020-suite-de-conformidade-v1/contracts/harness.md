# Contrato da suíte — #20
Objetivo: adicionar programas sem alterar o teste de execução.
Conceito: cada par especifica um comportamento observável da v1.

- tests/conformance/nome.clite executa pela CLI; nome.out contém stdout exato em UTF-8.
- Nome do teste inclui o caso; descoberta ordenada; .out ausente e suíte vazia falham.
- A suíte real tem pelo menos 10 programas, selecionáveis por -m conformance.
- Sucesso exige código 0, stderr vazio e igualdade de saída; só CRLF/LF são equivalentes.
- Após 5 segundos, o programa é encerrado e falha com seu nome; o seguinte ainda roda.
- Fixtures verify_conformance(Path) e discover_conformance(Path) atendem os testes internos.

Aceite: US1/US2 e casos inválidos temporários.
Fora de escopo: manifestos, normalização de espaços e OO.
Risco: aprovação vazia; descoberta falha sem pares.
Referências: docs/03 §7, docs/06 §5 e FR-001–FR-008.
