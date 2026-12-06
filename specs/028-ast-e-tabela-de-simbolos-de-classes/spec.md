# Especificação — feat: 028

## Objetivo
Representar classes e construir uma tabela semântica imutável para herança,
campos, construtores e assinaturas.

## Critérios verificáveis
| ID | Critério |
| --- | --- |
| C1 | `ClassInfo` expõe nome, ancestral, campos, métodos, construtor e `MethodInfo`/`ConstructorInfo` expõem assinaturas. |
| C2 | Classes duplicadas, ciclos, campos duplicados/ocultos e métodos duplicados produzem E3101–E3104. |
| C3 | A tabela sobe ancestrais e lista campos visíveis herdados, sem alterar a AST. |
| C4 | AST e sequências de membros continuam `dataclass(frozen=True)`/tuplas. |

## Fora de escopo
- Checagem de tipos de expressões OO, override e execução.
- Alterações no parser além do contrato já entregue por #27.

## Riscos
- Classes declaradas fora da ordem exigem resolução posterior do ancestral.
- Ciclos devem ser detectados sem recursão infinita.

## Referências
Ticket #28; `docs/01` §6; `docs/02` §§4–6; Tucker/Noonan §§13.2.1, 13.2.3 e 5.8; Compiladores §6.3.
