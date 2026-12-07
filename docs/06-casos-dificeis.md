# Casos difíceis e como tratá-los

> Lista viva. Cada linha vira um teste (`tests/unit` ou `tests/errors`) e, quando
> necessário, um ticket. Se você encontrou um caso novo, adicione antes de
> corrigir.
>
> As seções 1–4 descrevem o núcleo v1. Casos de classes e objetos ficam
> identificados separadamente como futuros e pertencem ao desenho de `docs/02`.

## 1. Léxico

| Caso | Entrada | Comportamento esperado |
| --- | --- | --- |
| Maior casamento | `whilea` | um identificador, não `while` + `a` |
| Operador composto | `a<=b` | tokens `a`, `<=`, `b` |
| Operador quebrado | `a < = b` | `<` e `=`; erro sintático em `=` |
| Float malformado | `5.` / `.5` | erro léxico `E1001` |
| Float com dois pontos | `1.2.3` | `1.2` seguido de erro em `.` |
| Char vazio | `''` | erro léxico `E1001` |
| Char longo | `'ab'` | erro léxico `E1001` |
| Char imprimível | `' '` | válido (espaço é imprimível) |
| Comentário | `// x = 1;` | ignorado até a nova linha |
| Comentário no fim do arquivo | `int main() { } // fim` | válido |
| Barra ambígua | `a / b` vs `a // b` | divisão vs comentário |
| Caractere inválido | `@`, `#`, `&` sozinho | `@` e `#`: `E1001`; `&` ou `\|` sozinho: `E1002`; com linha/coluna |
| Palavra reservada | `int while;` | erro léxico ou sintático claro |
| Palavra da v2 na v1 | `int class;` | erro: `class` é reservada |

## 2. Sintático

| Caso | Entrada | Comportamento esperado |
| --- | --- | --- |
| `else` pendente | `if (a) if (b) x = 1; else x = 2;` | `else` pertence ao `if` interno |
| Bloco sem `;` | `{ x = 1; }` | válido: bloco não leva `;` |
| `;` solto | `;` | comando `Skip`, válido |
| Comparação encadeada | `a < b < c` | erro: relacionais não associativos |
| Igualdade encadeada | `a == b == c` | erro |
| Atribuição como expressão | `x = y = 1;` | erro sintático |
| Falta de `;` | `x = 1` | erro no token seguinte |
| Declaração sem tipo | `x;` | erro: esperava tipo |
| Array com tamanho variável | `int v[n];` | erro: tamanho é literal |
| Array sem tamanho | `int v[];` | erro |
| Vírgula em declaração | `int a, b;` | válido |
| Múltiplos arrays | `int a[2], b;` | válido |
| `main` errado | `void main()` | erro: `main` é `int` |
| Código após `}` | `int main() {} x = 1;` | erro: fim inesperado |
| Dois `;` ausentes | `x = 1` e `y = 2` sem `;` | padrão: 1 erro; `--max-errors 2`: 2 erros, em ordem de linha |
| `else` órfão repetido | `else else else` | termina; cada recuperação consome ≥1 token |
| Erro no fim do arquivo | `x =` sem mais nada | 1 erro (`}` ausente na mesma posição não repete) |
| Erro léxico após erro sintático | `x = 2 @` com `--max-errors 5` | erros já coletados + o léxico; encerra |

## 3. Semântico / tipos

| Caso | Entrada | Comportamento esperado |
| --- | --- | --- |
| Não declarada | `x = 1;` sem declarar | `E3001` |
| Duplicada | `int x; int x;` | `E3002` |
| `float` recebe `int` | `float x; x = 1;` | válido (A.4.2c) |
| `float` recebe `bool` | `float x; x = true;` | `E3003` |
| `int` recebe `float` | `int x; x = 2.5;` | `E3003` |
| `int` recebe `char` | `char c; int x; x = c;` | válido |
| `char` recebe `int` | `char c; c = 65;` | `E3003` (use `char(65)`) |
| `bool` em aritmética | `true + 1` | `E3004` |
| `int` em condição | `if (1) …` | `E3005` |
| Tipos mistos | `1 + 2.0` | `E3004` (use `float(1) + 2.0`) |
| `%` em float | `2.0 % 1.0` | `E3004` |
| `bool()` | `bool(1)` | `E3007` |
| `!` em int | `!1` | `E3006` |
| `-` em bool | `-true` | `E3006` |
| Índice não inteiro | `v[1.0]` | `E3008` |
| Conversão de tipo não aceito | `int(true)`, `int(1)`, `float(2.0)` | `E3006` (D-18) |
| Array sem índice | `int v[5]; v` | `E3009` |
| Índice em variável simples | `int x; x[0]` | `E3009` |
| `undef` | `int x; x = x + 1;` | `E4001` na execução |

## 4. Execução

| Caso | Entrada | Comportamento esperado |
| --- | --- | --- |
| Divisão por zero | `1 / 0` | `E4002` |
| Resto por zero | `1 % 0` | `E4002` |
| Divisão `float` por zero | `1.0 / 0.0` | `E4002` (D-20, sem `inf`) |
| Índice negativo | `v[-1]` | `E4003` (expressão válida, execução falha) |
| Índice no limite | `v[10]` em `int v[10]` | `E4003` |
| Array vazio | `int v[0]; v[0]` | `E4003` (D-21) |
| `char` fora da faixa | `char(300)`, `char(-1)` | `E4004` (D-23) |
| `while` infinito | `while (true) ;` | não trava os testes: use timeout no harness |
| Truncamento | `7 / 2` | `3` |
| Divisão negativa | `-7 / 2` | `-3` (trunca em direção a zero) |
| Curto-circuito | `false && (1 / 0 == 0)` | `false`, sem erro |
| Curto-circuito `\|\|` | `true \|\| (1 / 0 == 0)` | `true`, sem erro |

### 4.1 Casos OO (futuros)

Estes casos não fazem parte da gramática v1; documentam comportamentos previstos
para a extensão descrita em `docs/02`.

| Caso | Entrada | Comportamento esperado |
| --- | --- | --- |
| Aliasing de objeto | `a = c; a.pernas = 3;` | muda também `c.pernas` |
| Campo `undef` | `print(c.pernas);` após `new` | `E4102` |
| Método sem `return` | caminho que cai no fim | `E4103` |
| Construtor implícito | classe sem construtor; `new C()` | válido; campos iniciam `undef` |
| Construtor com parâmetros | `new Ponto(1, 2)` | inicializa e altera estado observável |
| Nome inválido | construtor com nome diferente da classe | `E3111` |
| Construtor duplicado | duas declarações na mesma classe | `E3112` |
| Argumento incompatível | aridade/tipo incorreto em `new C(...)` | `E3113` |
| Retorno em construtor | `return 1;` no corpo | `E3114` |
| Chamada indevida | `obj.C();` | `E3115` |
| Superclasse sem construtor vazio | `class B extends A` com `A` só parametrizada | `E3116` |

## 5. Como testar

- Erros: `uv run pytest tests/unit -q` (os diagnósticos ficam nos testes de
  lexer, parser, semântica e interpretação; a posição esperada é sempre
  conferida como `(codigo, linha, coluna)`).
- Programas válidos: `uv run pytest -m conformance -q`.
- O harness de conformidade impõe **timeout de 5 s** por programa, para que
  `while (true)` falhe o teste em vez de travar o CI.
- Todo caso desta tabela precisa de teste com o mesmo nome do caso, para que a
  documentação e a suíte não divirjam.

## 6. Lacunas rastreáveis após a revisão do ticket #25

Estas linhas não mudam a semântica aceita. Elas registram a diferença entre a
v1 implementada e o desenho OO futuro, ou uma cobertura que ainda precisa de
checagem humana.

| ID | Lacuna | Estado | Próxima ação rastreável |
| --- | --- | --- | --- |
| L-01 | Gramática OO ainda não pertence à v1 | Futura | #26 atualiza o desenho e o delta documental |
| L-02 | Classes, `new`, campos, `this` e chamadas ainda não são v1 | Futura | #27–#29 implementam em incrementos |
| L-03 | Tipos OO, override e despacho dinâmico ainda não têm execução v1 | Futura | #30–#31; demos em #32 |
| L-04 | Tutorial e exemplos OO dependem da implementação | Futura | #34, após #26–#32 |
| L-05 | Relação caso ↔ teste deve ser conferida no gate | Verificada no QA #36 | `checklists/036-qa-final-evidencias.md`; revisão humana da matriz antes do release |

Não foi encontrada lacuna sem estado ou sem próximo responsável. D-01–D-23
continuam aceitas conforme a matriz de revisão em [`docs/05-decisoes.md`](05-decisoes.md);
“Futura” nesta tabela descreve implementação, não rejeição da decisão.

## Regress?es da consolida??o

| Caso | Esperado | Teste |
| --- | --- | --- |
| Ciclo com m?todo ou ancestral ausente | `E3102`, sem travar; preservar duplicidade independente em main | `tests/errors/test_hierarchy.py` |
| Escopos de m?todos/construtores | Sem acesso a main; duplicidades E3002; campos impl?citos e this equivalentes | `tests/unit/semantic/test_oo_scopes.py` |
| Arrays em m?todos/construtores e campos herdados | Resolver local/campo; manter E4001/E4003 e proibir arrays de objetos (E2001) | `tests/unit/interpreter/test_oo_arrays.py` |
| Tipos de argumentos, retornos, void e classes | Convers?es atribu?veis na execu??o; E3105/E3110/E3117/E3118 para contratos inv?lidos | `tests/unit/semantic/test_oo_call_types.py` |
| Impress?o de objetos e ciclos | Ordem base?derivada; undef; arrays; ciclo C{...}; aliases repetidos sem ciclo | `tests/unit/interpreter/test_object_printing.py` |
