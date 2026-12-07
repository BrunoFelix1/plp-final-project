# Changelog

Todas as mudanças relevantes do CLite são registradas neste arquivo.

## [1.0.0] — release preparada

Esta versão consolida o núcleo didático e a extensão CLite-OO em um marco
reproduzível. A tag e a GitHub Release devem ser criadas somente após o merge
do PR desta branch; o procedimento está em [`docs/demo.md`](docs/demo.md).

### Linguagem

- núcleo com `int`, `bool`, `float`, `char`, arrays, controle e expressões;
- classes, campos, métodos, `extends`, `new`, `this`, `return`, `void`;
- override e despacho dinâmico para demonstrar polimorfismo;
- diagnósticos com código, posição e recuperação sintática configurável.
- construtores mínimos e escopos próprios para métodos/construtores;
- campos implícitos, arrays locais/herdados e coerções em chamadas/retornos;
- validação segura de hierarquias, tipos declarados, void e override;
- impressão determinística de objetos, inclusive grafos com ciclos;
- comandos com `this` e receptores compostos, respeitando a gramática normativa.

### Ferramentas e documentação

- CLI com `tokens`, `parse`, `check`, `run` e `--version`;
- exemplos léxicos, do núcleo e OO, com suíte de conformance;
- gramática congelada em `docs/01-linguagem-clite.md`;
- manual, tutorial e roteiro de demonstração preservados e alinhados à CLI.
- CI em Linux/Windows, Python 3.12/3.13, com instalação isolada do wheel;
- cobertura geral mínima de 85% e cobertura integral dos caminhos críticos;
- conformidade por subprocesso com timeout também no Windows.

### Verificação

O PR registra os resultados de `make check`, `make magic`, `git diff --check`,
`uv run clite --version`, `uv run pytest -m conformance -q` e da validação de
todos os exemplos.

## [Unreleased]

Reservado para mudanças posteriores à release 1.0.0.
