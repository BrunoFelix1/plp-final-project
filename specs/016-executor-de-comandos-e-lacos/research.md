# Research: Executor de comandos e laços

## R1 — `while` iterativo

- **Decision**: `while self._is_true(test, state): self.execute(body, state)`.
- **Rationale**: a regra do livro `M(while b s, σ) = M(while b s, M(s, σ))` é recursão de
  cauda; o Python não elimina chamadas de cauda e para em ~1000 níveis
  (`RecursionError`). O laço Python tem o mesmo significado sem limite de voltas.
- **Alternatives**: recursão literal (quebra com 1000 voltas); `sys.setrecursionlimit` (frágil).

## R2 — Alargamento na atribuição (D-19)

- **Decision**: antes de gravar, `float ← IntValue(n)` vira `FloatValue(float(n))` e
  `int ← CharValue(c)` vira `IntValue(ord(c))`; os demais casos gravam o valor como está.
- **Rationale**: o `ProgramChecker` aceita esses pares (`ASSIGNABLE_TYPES`,
  `semantic/checker.py`). Sem converter, `float f; f = 1; f / 2.0` misturaria `int` e
  `float` e cairia no `E9000` de "expressão não checada" do avaliador.
- **Alternatives**: converter só na leitura (espalha a regra); deixar o checker inserir
  `Convert` na AST (a AST é imutável e o checker não reescreve nós, D-16).

## R3 — Tipo declarado da variável

- **Decision**: `type_of(value)` em `values.py`: `Undef(t) → t`, `IntValue → "int"` etc.
- **Rationale**: o estado só guarda valores do tipo declarado (por R2), então o tipo do
  valor atual é o tipo da variável. Evita um segundo mapa no `State`, e o 017 reaproveita
  para mostrar o tipo no `--dump-state`.
- **Alternatives**: guardar `nome → tipo` no `State` (duplica a informação); consultar a
  `SymbolTable` (o executor passaria a depender da fase semântica).

## R4 — Estado alterado no lugar

- **Decision**: `execute(command, state) -> None` altera via `State.set`; `run` cria o
  estado inicial e o devolve no fim.
- **Rationale**: escopo único (D-06) e API combinada no 015 (CHK019). Copiar o estado
  a cada comando é caro e não muda o resultado observável.
- **Alternatives**: `execute` devolvendo um novo `State` (puro, mas copia a cada volta do laço).

## R5 — Atribuição a array

- **Decision**: alvo `ArrayRef` → `RuntimeCliteError` `E9000` "arrays: ticket 018".
- **Rationale**: mesmo comportamento da leitura de `ArrayRef` no 015.
