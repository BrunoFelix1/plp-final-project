# Especificação: manual da linguagem e tutorial

## Objetivo
Entregar documentação em português que permita aprender a CLite, executar um
primeiro programa e consultar a semântica implementada sem depender de
conhecimento tácito.

## Histórias de usuário

### US1 — Aprender o núcleo v1 (P1)
Como estudante, quero consultar sintaxe, tipos, semântica e erros da v1 para
escrever programas válidos e entender diagnósticos.

**Aceitação:** o manual cobre léxico, gramática, precedência, tipos, execução,
erros com códigos e limites; cada construção tem exemplo e saída verificável.

### US2 — Executar o primeiro programa (P1)
Como iniciante, quero seguir um caminho do clone ao `clite run` para reproduzir
um programa e sua saída real.

**Aceitação:** o tutorial inclui pré-requisitos, `uv sync`, arquivo completo,
comandos reais, saída capturada e solução de problemas comuns.

### US3 — Entender o desenho OO (P2)
Como estudante avançado, quero distinguir v1 implementada de CLite-OO futura.

**Aceitação:** a documentação apresenta classes, herança, `new`, `this`,
sobreescrita e polimorfismo apenas como desenho de `docs/02`, sem inventar
execução; exemplos OO são marcados como não executáveis até a v2.

## Requisitos funcionais
- **RF1:** `docs/manual.md` deve ser referência de consulta da v1 e alinhar-se
  a `docs/01`–`docs/06`.
- **RF2:** `docs/tutorial.md` deve ser reproduzível em Linux/macOS/WSL com os
  comandos existentes no README.
- **RF3:** README deve apontar para manual e tutorial e preservar o comando de
  cobertura do PR #70.
- **RF4:** divergências detectadas em `docs/01` devem ser corrigidas
  cirurgicamente, sem introduzir construções fora do escopo.

## Fora de escopo
API interna, tradução, implementação da v2 OO e novos recursos da linguagem.

## Critérios de sucesso
- Um leitor consegue chegar da instalação à saída do primeiro programa apenas
  com o tutorial.
- Cada seção do manual tem exemplos cuja saída foi executada ou é explicitamente
  identificada como desenho futuro.
- `make check`, `make magic` e `git diff --check` passam.

## Referências
Ticket #34; `docs/01`–`docs/06`; Tucker e Noonan, Apêndice A, §A.1–A.6;
*Compiladores*, Apêndice A, §A.1–A.9.
