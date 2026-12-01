# Contrato: executor de comandos

## `clite.interpreter.evaluator.Evaluator`

```python
class Evaluator:
    def run(self, program: Program) -> State: ...
    def execute(self, command: Command, state: State) -> None: ...
    def evaluate(self, expression: Expression, state: State) -> DefinedValue: ...  # 015
```

| Comando | Efeito em `state` |
| --- | --- |
| `Skip` | nenhum |
| `Block(commands)` | executa cada comando em ordem; vazio = nenhum |
| `Assign(VarRef, fonte)` | `state.set(nome, alargar(evaluate(fonte), tipo declarado))` |
| `Assign(ArrayRef, …)` | `RuntimeCliteError` `E9000` "arrays: ticket 018" |
| `If(teste, then, else)` | executa `then` se o teste for `true`; senão `else` (se houver) |
| `While(teste, corpo)` | repete `corpo` enquanto o teste for `true` |

`run(program)` = `State.initial(program.declarations)`, depois `execute` de cada
comando em ordem; devolve o estado final.

## Garantias

- Supõe programa checado (#14); não repete a checagem de tipos nem de declaração.
- Para no primeiro erro (D-12): `E4001`/`E4002` do avaliador sobem sem mudança.
- Não altera a AST; o estado só muda por `State.set`.
- Atribuição avalia a fonte antes de gravar: se a fonte falha, o alvo não muda.
- `evaluator.py` não importa `clite.semantic` (fluxo de fases, AGENTS.md §4).

## Exemplo

```python
program = Parser("int main() { int x; x = 1; x = x + 2; }").parse_program()
Evaluator().run(program).get("x")  # IntValue(value=3)
```
