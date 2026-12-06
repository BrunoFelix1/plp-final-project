# Plano: manual da linguagem e tutorial

## Contexto técnico
Documentação Markdown em `docs/`, sem dependências novas. A implementação
existente é consultada como evidência para comandos e saídas; `docs/01` é a
fonte da verdade da gramática v1 e `docs/02` é o desenho OO.

## Decisões
| Decisão | Motivo |
|---|---|
| Separar manual de tutorial | consulta rápida e percurso guiado têm objetivos distintos |
| Exemplos mínimos executáveis | reduzem divergência entre texto e interpretador |
| Seção OO rotulada como futura | evita prometer construções ainda não implementadas |
| Linkar `docs/01` em vez de duplicar toda a gramática | mantém uma fonte normativa e facilita manutenção |

## Arquivos
- Criar `docs/manual.md` com sintaxe, tipos, semântica, erros, exemplos e OO.
- Criar `docs/tutorial.md` com instalação, primeiro programa, comandos e saídas.
- Atualizar `README.md`, preservando o comando de cobertura do PR #70.
- Atualizar `docs/01-linguagem-clite.md` apenas para vínculo/versionamento se
  necessário, sem alterar a gramática implementada.

## Verificação
Executar os comandos copiados do tutorial, `make check`, `make magic` e
`git diff --check`; revisar links e conferir que exemplos v1 não usam recursos
OO futuros.

## Riscos
- Saída pode variar entre versões: usar apenas programas determinísticos.
- O desenho OO pode ser confundido com v1: rotular cada exemplo futuro.
- Sobreposição com #24: manter literalmente as linhas de cobertura no README.
