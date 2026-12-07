# Manual da linguagem CLite v1.0.0

Este manual é um guia de consulta da **CLite com OO básica**, construída sobre a
linguagem didática de Tucker e Noonan. A gramática normativa e completa está em
[`01-linguagem-clite.md`](01-linguagem-clite.md); este texto explica como ler,
escrever e executar programas. A arquitetura das fases está em
[`03-arquitetura-frontend.md`](03-arquitetura-frontend.md).

> **Escopo:** a release implementada tem um programa `int main`, quatro tipos
> primitivos, arrays fixos, atribuição, blocos, `if`, `while`, expressões e a
> extensão OO documentada em `docs/01`.

## 1. Um programa mínimo

```c
int main() {
    print(2 + 3 * 4);
}
```

O resultado é `14`: a multiplicação tem precedência maior que a soma. O
programa passa por lexer (caracteres para tokens), parser (tokens para AST),
checagem semântica (nomes e tipos) e interpretador (estado para saída).

## 2. Vocabulário e sintaxe

Espaços, tabulações, novas linhas e comentários `// até o fim da linha` são
ignorados. Identificadores começam com letra e continuam com letras ou
dígitos: `contador`, `a1`. Palavras reservadas não podem ser identificadores:
`int`, `bool`, `float`, `char`, `if`, `else`, `while`, `main`, `print`, além
das palavras reservadas da OO (`class`, `extends`, `new`, `this`,
`return`, `void`).

Tipos e literais:

| Tipo | Literal | Exemplo |
|---|---|---|
| `int` | inteiro decimal | `-7`, `42` |
| `float` | dígitos, ponto, dígitos | `3.14`, `0.5` |
| `bool` | `true` ou `false` | `true` |
| `char` | exatamente um caractere ASCII entre `'` | `'A'` |

Um `float` exige dígitos dos dois lados do ponto (`5.` e `.5` são inválidos),
e caracteres não possuem escapes no núcleo. O lexer usa maior casamento:
`whilea` é um identificador e `<=` é um único operador.

### Declarações e comandos

Variáveis locais são declaradas no início de `main`, de métodos ou de
construtores. Uma declaração termina em `;` e aceita uma lista:

```c
int contador, limite;
float media;
bool pronto;
char inicial;
int notas[3];
```

Arrays têm tamanho inteiro fixo, inclusive zero, e índices começam em zero.
Blocos agrupam comandos, mas não criam um novo escopo:

```c
contador = 0;
while (contador < 3) {
    notas[contador] = contador * 10;
    contador = contador + 1;
}
if (notas[1] == 10) print('S'); else print('N');
```

Os comandos disponíveis são `;` (não fazer nada), bloco, atribuição, `if`
com `else` opcional e `while`. A instrução `print(expressão);` é o apoio de
saída adotado no projeto. Não há `for`, `do/while`, `break`, strings ou
funções de topo definidas pelo programador; as operações OO são métodos.

### Expressões

Da maior para a menor precedência:

| Nível | Operadores | Regra |
|---|---|---|
| 1 | `-`, `!` | unários, prefixos |
| 2 | `*`, `/`, `%` | esquerda |
| 3 | `+`, `-` | esquerda |
| 4 | `<`, `<=`, `>`, `>=` | não associativos |
| 5 | `==`, `!=` | não associativos |
| 6 | `&&` | esquerda, curto-circuito |
| 7 | `\|\|` | esquerda, curto-circuito |

Parênteses alteram a ordem. `a < b < c` e `a == b == c` são erros sintáticos,
não comparações encadeadas. `=` atribui; `==` compara.

## 3. Tipos e conversões

O verificador rejeita um programa antes da execução quando um nome não existe,
é declarado duas vezes ou recebe uma expressão incompatível.

| Contexto | Permitido |
|---|---|
| atribuição para `float` | `float` ou `int` |
| atribuição para `int` | `int` ou `char` |
| atribuição para `bool` | `bool` |
| atribuição para `char` | `char` |
| aritmética | dois `int` ou dois `float` do mesmo tipo |
| comparação | operandos do mesmo tipo |
| condição | somente `bool` |

O alargamento `int` para `float` ocorre na atribuição e nas passagens de
argumentos/retornos compatíveis. Em uma expressão, escreva a conversão
explicitamente: `float(1) + 2.0`. Conversões
válidas são `int(float ou char)`, `float(int)` e `char(int)` com valor de
`0` a `127`. `bool(x)` não é uma conversão da CLite.

```c
int main() {
    int inteiro;
    float real;
    char letra;
    inteiro = int(3.9);  // 3
    real = float(2);     // 2.0
    letra = char(65);    // A
    print(inteiro); print(real); print(letra);
}
```

## 4. Semântica observável

- Variáveis e posições de array começam como `undef`; ler uma sem valor é
  `E4001`.
- `int / int` e `int % int` truncam em direção a zero. Divisão ou resto por
  zero é `E4002`, inclusive para `float`.
- Índices válidos estão em `[0, tamanho)`; fora dela é `E4003`.
- `char(n)` fora de `[0, 127]` é `E4004`.
- `&&` e `||` têm curto-circuito e avaliam da esquerda para a direita.
- Relacionais produzem `bool`; `false < true`.
- A atribuição copia valores primitivos. A ordem de avaliação é esquerda para
  direita, exceto o ramo não necessário do curto-circuito.

Exemplo determinístico:

```c
int main() {
    print(2 + 3 * 4); print((2 + 3) * 4);
    print(-7 / 2); print(-7 % 2); print(10 - 3 - 2);
}
```

Saída:

```text
14
20
-3
-1
5
```

## 5. Diagnósticos e fases

Todo erro informa código, linha e coluna, em português. As faixas são:

| Faixa | Fase | Exemplos |
|---|---|---|
| `E1xxx` | léxico | `E1001` para literal malformado; `E1002` para operador inválido |
| `E2xxx` | sintático | token inesperado, `;` ausente ou expressão encadeada |
| `E3xxx` | semântico | `E3001` nome ausente, `E3003` atribuição incompatível |
| `E4xxx` | execução | `E4001` undef, `E4002` divisão por zero, `E4003` índice |

Por exemplo, `int main() { int x; print(x); }` produz:

```text
erro E4001 (linha 1, coluna 27): variável 'x' usada sem valor (undef)
```

O comando `clite run arquivo.clite` executa o fluxo completo e só chega ao
interpretador depois do parser e do checker. `tokens` mostra a primeira fase.
Os subcomandos `parse` e `check` estão disponíveis para inspeção da AST e
checagem semântica; `run` executa o programa depois dessas fases.

## 6. Orientação a objetos (CLite-OO)

`docs/02-extensao-oo.md` registra o desenho e as decisões da extensão. A
release implementa `class`, campos, métodos, `extends`, `new`, `this`, `return`,
`void`, acesso por ponto, sobreescrita e despacho dinâmico. Também define
tipos estático/dinâmico, herança simples e objetos por referência.

O exemplo abaixo pode ser executado com a CLI atual:

```c
class Animal { void fala() { print(0); } }
class Cachorro extends Animal { void fala() { print(1); } }
int main() {
    Animal animal;
    animal = new Cachorro();
    animal.fala();
}
```

O programa imprime `1`: o tipo estático autoriza a chamada e a classe concreta
escolhe o método. Construtores usam o nome da classe, não têm retorno e recebem
argumentos de `new C(args)`. Sem declaração há um construtor vazio implícito;
os ancestrais são inicializados primeiro por chamada implícita sem argumentos.

Métodos/construtores possuem parâmetros e locais próprios, sem acesso às
variáveis de `main`. Campos podem ser acessados pelo nome ou por `this.campo`.
Arrays primitivos locais e campos-array usam `v[i]` dentro desse ambiente.
`print(obj)` mostra a classe dinâmica e seus campos; ciclos terminam em
`Classe{...}`. Chamadas `void` são comandos e não podem ser usadas como valores.

Continuam fora do escopo: `null`, sobrecarga, interfaces, arrays de objetos,
construtores sobrecarregados e `super(...)` explícito.

## 7. Próximas leituras

Leia a gramática completa em [`docs/01`](01-linguagem-clite.md), as decisões em
[`docs/05`](05-decisoes.md) e os casos de borda em [`docs/06`](06-casos-dificeis.md).
Para acompanhar o fluxo lexer → parser → AST → semântico → interpretador,
consulte [`docs/03`](03-arquitetura-frontend.md).
