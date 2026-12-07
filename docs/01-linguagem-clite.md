# CLite: a linguagem que vamos interpretar

> Fonte: TUCKER, A. B.; NOONAN, R. *Linguagens de Programação: Princípios e
> Paradigmas*, 2. ed., capítulo 2 (a partir de 2.3) e Apêndice A.
>
> Este documento é a **fonte da verdade** da linguagem neste repositório. Se o
> código divergir daqui, o código está errado — ou este documento precisa de um
> ticket `docs:` que justifique a mudança.
>
> **Status da gramática:** congelada para a release **v1.0.0**. Ela descreve a
> gramática implementada na branch de release, incluindo classes, herança,
> polimorfismo e sobreescrita. `docs/02` preserva o histórico e as decisões do
> desenho da extensão OO; qualquer mudança futura exige novo ticket e atualização
> desta fonte de verdade.
>
> Para uma leitura guiada, consulte o [manual da linguagem](manual.md) e o
> [tutorial](tutorial.md). Eles não substituem esta gramática normativa.

## 1. O que é CLite

CLite é um subconjunto de C criado pelos autores do livro para ensinar sintaxe,
sistemas de tipos e semântica sem o ruído de uma linguagem real. Tem um único
ponto de entrada (`main`), variáveis de quatro tipos primitivos, arrays de
tamanho fixo, atribuição, `if`/`else`, `while`, blocos e expressões com
precedência bem definida. Não tem entrada/saída, funções definidas pelo
programador, nem bibliotecas — no núcleo.

O objetivo do projeto é **entender a construção de uma linguagem**, por isso a
implementação segue as fases do front-end descritas em *Compiladores:
Princípios, Técnicas e Ferramentas* (Apêndice A): léxico → sintático →
semântico → execução.

## 2. Camadas da definição

| Camada | O que define | Onde vive |
| --- | --- | --- |
| Sintaxe léxica | caracteres → tokens (identificadores, literais, palavras reservadas, operadores, pontuação) | `src/clite/lexer/` |
| Sintaxe concreta | tokens → árvore de análise conforme a gramática | `src/clite/parser/` |
| Sintaxe abstrata | forma canônica da árvore usada pelo restante do interpretador | `src/clite/ast/` |
| Sistema de tipos | quais programas são válidos antes de executar | `src/clite/semantic/` |
| Semântica | o que o programa faz quando executado | `src/clite/interpreter/` |

### 2.1 Glossário mínimo

| Termo | Definição para estudo |
| --- | --- |
| Token | unidade classificada pelo lexer, como `INT`, `IDENT` ou `PLUS`; carrega o lexema e sua posição. |
| Lexema | sequência de caracteres do programa que originou um token, como `while`, `contador` ou `<=`. |
| AST (sintaxe abstrata) | árvore canônica produzida a partir da análise; mantém o que importa para tipos e execução, sem pontuação desnecessária. |
| Parser | fase que recebe tokens, aplica a gramática concreta e constrói a árvore sintática/AST. |
| Tabela de símbolos | estrutura que associa cada nome declarado ao seu tipo e às informações necessárias para resolvê-lo. |
| Type checking (checagem de tipos) | análise semântica que verifica as regras de tipos antes da execução e rejeita programas inválidos. |

As diferenças entre as camadas aparecem na tabela acima e na arquitetura do
front-end em [`03-arquitetura-frontend.md`](03-arquitetura-frontend.md).

## 3. Gramática concreta (GClite)

Notação: `{ x }` = zero ou mais; `[ x ]` = opcional. **Cuidado:** na gramática
original do livro, `Identificador [ [ Inteiro ] ]` significa *identificador
opcionalmente seguido de `[ Inteiro ]`* — os colchetes internos são a sintaxe do
array, os externos são a metanotação de “opcional”. Não existem colchetes
duplos na linguagem.

```ebnf
Programa        → { DeclaraçãoClasse } int main ( ) { Declarações Comandos }
DeclaraçãoClasse → class Identificador [ extends Identificador ] { { Membro } }
Membro          → DeclaraçãoCampo | DeclaraçãoMétodo | DeclaraçãoConstrutor
DeclaraçãoCampo → Tipo Identificador [ [ Inteiro ] ] { , Identificador [ [ Inteiro ] ] } ;
DeclaraçãoMétodo → TipoRetorno Identificador ( Parâmetros ) { Declarações Comandos }
DeclaraçãoConstrutor → Identificador ( Parâmetros ) { Declarações Comandos }
TipoRetorno     → Tipo | void
Tipo            → int | bool | float | char | Identificador
Parâmetros      → [ Parâmetro { , Parâmetro } ]
Parâmetro       → Tipo Identificador
Declarações     → { Declaração }
Declaração      → Tipo Identificador [ [ Inteiro ] ] { , Identificador [ [ Inteiro ] ] } ;
Comandos        → { Comando }
Comando         → ; | Bloco | Atribuição | ComandoSe | ComandoEnquanto
                 | Chamada ; | return [ Expressão ] ; | print ( Expressão ) ;
Chamada         → ChamadaImplícita | Pósfixo . Identificador ( Argumentos )
ChamadaImplícita → Identificador ( Argumentos )
Bloco           → { Comandos }
Atribuição      → Alvo = Expressão ;
Alvo            → Identificador [ [ Expressão ] ]
                 | Identificador . Identificador { . Identificador }
                 | this . Identificador { . Identificador }
ComandoSe       → if ( Expressão ) Comando [ else Comando ]
ComandoEnquanto → while ( Expressão ) Comando

Expressão       → Conjunção { || Conjunção }
Conjunção       → Igualdade { && Igualdade }
Igualdade       → Relação [ OpIgual Relação ]
OpIgual         → == | !=
Relação         → Adição [ OpRel Adição ]
OpRel           → < | <= | > | >=
Adição          → Termo { OpAdição Termo }
OpAdição        → + | -
Termo           → Fator { OpMult Fator }
OpMult          → * | / | %
Fator           → [ OpUn ] Pósfixo
OpUn            → - | !
Primário        → Identificador [ [ Expressão ] ] | this | new Identificador ( Argumentos )
                 | ChamadaImplícita | Literal | ( Expressão ) | TipoPrimitivo ( Expressão )
Pósfixo         → Primário { . Identificador [ ( Argumentos ) ] }
Argumentos      → [ Expressão { , Expressão } ]
TipoPrimitivo   → int | bool | float | char

Identificador   → Letra { Letra | Dígito }
Letra           → a | … | z | A | … | Z
Dígito          → 0 | … | 9
Literal         → Inteiro | Booleano | PontoFlutuante | Caractere
Inteiro         → Dígito { Dígito }
Booleano        → true | false
PontoFlutuante  → Inteiro . Inteiro
Caractere       → ' CaractereASCII '
```

O Apêndice A reescreve as regras de expressão no estilo “pós-fixado”
(`Adição → Termo { Termo AddOp }`). É a mesma linguagem, com outra notação; a
versão acima é a que o parser recursivo descendente segue.

### 3.1 Exemplos válidos

```c
int main() {
    int i, j;
    float x;
    int v[10];
    i = 0;
    while (i < 10) {
        v[i] = i * 2;
        i = i + 1;
    }
    if (v[3] == 6) j = 1; else j = 0;
    x = float(j) / 2.0;
}
```

```c
int main() {
    int a, b[3];
    bool ok;
    a = 1; b[0] = a + 1;
    ok = (a < b[0]) && !(a == b[0]);
}
```

Na extensão CLite-OO, classes vêm antes de `main`. Este exemplo executável
mostra override, upcast e campo herdado: a chamada por `animal` ainda usa a
implementação de `Cachorro` porque o despacho observa a classe dinâmica.

```c
class Animal { int pernas; Animal() { this.pernas = 4; } void fala() { print(0); } }
class Cachorro extends Animal { Cachorro(int pernasInicial) { this.pernas = pernasInicial; } void fala() { print(1); } }
int main() {
    Animal animal; Cachorro cachorro;
    cachorro = new Cachorro(4);
    animal = cachorro; animal.fala(); print(animal.pernas);
}
```

## 4. Sintaxe léxica

### 4.1 Alfabeto

ASCII imprimível. Espaço, tabulação (`\t`), retorno de carro (`\r`) e nova
linha (`\n`) são **espaço em branco** e não geram token. Comentários começam
com `//` e vão até o fim da linha (convenção de C++).

### 4.2 Tokens

| Grupo | Lexemas (tokens) |
| --- | --- |
| Palavras reservadas | `bool` `char` `class` `else` `extends` `false` `float` `if` `int` `main` `new` `print` `return` `this` `true` `void` `while` |
| Identificadores | letra seguida de letras/dígitos: `x`, `contador`, `a1` |
| Literais | inteiro (`42`), float (`3.14`), booleano (`true`), caractere (`'a'`) |
| Operadores |  `&&` `=` `==` `!=` `<` `<=` `>` `>=` `+` `-` `*` `/` `%` `!` `[` `]` `\|\|` |
| Pontuação | `;` `,` `{` `}` `(` `)` `.` |

Na tabela, **token** é a categoria reconhecida pelo lexer e **lexema** é o texto
concreto que pertence a essa categoria. `main` é **reservada em CLite** (difere
de C/C++, onde é um identificador especial). `void`, `class`, `extends`, `new`,
`this`, `return` e `print` entram na lista de reservadas já na v1, mesmo antes da
extensão OO, para que nenhum programa válido da v1 quebre na v2. Ver
`docs/05-decisoes.md` (D-03).

### 4.3 Regras de reconhecimento

1. **Maior casamento (maximal munch):** o lexer consome sempre a maior
   sequência que forma um token válido. `whilea` é um identificador, não
   `while` + `a`. `<=` é um token; `< =` são dois.
2. **Espaço em branco é separador, não conteúdo.** `a<b` e `a < b` produzem a
   mesma sequência de tokens.
3. **Float exige dígitos dos dois lados do ponto:** `5.0` e `0.5` valem;
   `5.` e `.5` não. Um ponto isolado não é token — produza `E1001`.
4. **Caractere:** exatamente um caractere imprimível entre aspas simples.
   `''` e `'ab'` são erro léxico. Não há escapes (`'\n'`) no núcleo.
5. **Comentário** não aninha e termina na nova linha; `//` dentro de um literal
   de caractere não é comentário.
6. Todo token carrega `linha` e `coluna` (1-based) para as mensagens de erro.

### 4.4 Palavras reservadas × identificadores

Uma palavra reservada **nunca** pode ser usada como nome de variável, array,
classe, campo, método ou função. O lexer resolve isso com uma tabela de
palavras-chave consultada antes de devolver um identificador. A pergunta “este
nome é reservado?” é respondida por uma função pública do lexer, usada pelo
parser, pela tabela de símbolos e pelos testes.

## 5. Precedência e associatividade

Da maior para a menor precedência:

| Nível | Operadores | Associatividade |
| --- | --- | --- |
| 1 | unário `-` `!` | nenhuma (prefixo) |
| 2 | `*` `/` `%` | esquerda |
| 3 | `+` `-` | esquerda |
| 4 | `<` `<=` `>` `>=` | **nenhuma** |
| 5 | `==` `!=` | **nenhuma** |
| 6 | `&&` | esquerda |
| 7 | `\|\|` | esquerda |

`a < b < c` é **erro sintático** em CLite: operadores relacionais e de
igualdade não são associativos. O mesmo para `a == b == c`. Essa é uma decisão
de projeto herdada de Ada que evita o bug silencioso de C.

## 6. Sintaxe abstrata (núcleo)

```text
Programa      = Programa(declarações, comandos)
               | Programa(classes, declarações, comandos)
Declaração    = VarDecl(nome, tipo) | ArrayDecl(nome, tipo, tamanho)
Comando       = Skip | Bloco(Comandos) | Atribuição(alvo, fonte)
              | Condicional(teste, então, senão?) | Laço(teste, corpo)
Expressão     = VarRef(nome) | ArrayRef(nome, índice) | Valor
              | Binário(op, esq, dir) | Unário(op, termo)
              | Conversão(tipo, termo)
Classe        = ClassDecl(nome, extends?, membros)
Membro        = FieldDecl(nome, tipo, tamanho?) | MethodDecl(nome, retorno, parâmetros, declarações, comandos)
              | ConstructorDecl(nome, parâmetros, declarações, comandos)
Expressão     = ... | ThisRef | NewObject(classe, argumentos) | MemberAccess(receptor, nome)
               | MethodCall(nome, argumentos, receptor?)
Comando       = ... | Return(expressão?) | Call(chamada)
Valor         = IntValor | FloatValor | BoolValor | CharValor
```

A extensão OO implementada nesta etapa acrescenta os nós imutáveis abaixo:

```text
Parâmetro     = Parameter(nome, tipo)
Campo         = FieldDecl(nome, tipo, tamanho?)
Método        = MethodDecl(nome, retorno, parâmetros, declarações, comandos)
Construtor    = ConstructorDecl(nome, parâmetros, declarações, comandos)
Classe        = ClassDecl(nome, ancestral?, membros)
Expressão OO  = ThisRef | NewObject(classe, argumentos) | MemberAccess(receptor, nome)
              | MethodCall(nome, argumentos, receptor?)
Comando OO    = Return(expressão?) | Call(chamada)
Programa      = Programa(declarações, comandos, classes)
```

`ClassDecl.members` contém `FieldDecl`, `MethodDecl` e `ConstructorDecl`; `Program.classes`
contém as classes antes do `main`. Os nós carregam posição (`line`, `column`) e
são `dataclass(frozen=True)`; as coleções são tuplas. A tabela de símbolos
derivada (`ClassInfo`/`MethodInfo`/`ConstructorInfo`) registra ancestralidade,
campos e assinaturas, sem executar ou checar expressões OO nesta etapa; a
execução dos campos, `this`, chamadas, checagem OO e despacho dinâmico descritos
nas §7–§8 estão implementados na versão consolidada.

Nesta notação, `declarações` e `comandos` são campos do nó `Programa`, não
produções da gramática concreta. `Conversão` representa `Tipo ( Expressão )` e
é uma expressão explícita na AST.

O comando `clite parse` exibe essa mesma árvore usando os nomes das classes
implementadas (`Program`, `VarDecl`, `ArrayDecl`, `Assign`, `If`, `While`,
`Block`, `Skip`, `Print`, `VarRef`, `ArrayRef`, `Binary`, `Unary`, `Convert` e
os literais). Os campos são indentados e as posições `line`/`column` aparecem
na saída. Com `--json`, cada nó usa `type` para o nome da classe e preserva o
tipo declarado de uma declaração no campo `value_type`.

Arrays são de tamanho fixo e o tamanho é um **literal inteiro** na declaração,
não uma expressão (`int v[n];` é erro). Blocos **não** introduzem escopo: cada
`main`, método ou construtor possui seu próprio ambiente (Apêndice A.3). Essa
é uma simplificação importante e uma pergunta clássica de prova.

## 7. Sistema de tipos (resumo das regras A.1–A.6)

1. Toda variável referenciada deve estar declarada; todo nome declarado é único.
2. Atribuição: `float ← float|int`, `int ← int|char`, `bool ← bool`,
   `char ← char`. O alargamento `int → float` vale só na atribuição (D-19);
   em expressões, misturar `int` e `float` exige `float(x)` (regra 4).
3. Condição de `if` e `while` deve ser `bool`. Não existe “0 é falso”.
4. Aritméticos exigem `int`/`float` nos dois lados e **os dois lados do mesmo
   tipo**; relacionais exigem o mesmo tipo dos dois lados; `&&`/`||` exigem
   `bool`.
5. `!` exige `bool`; `-` exige `int` ou `float`.
6. Conversões explícitas: `int(x)` aceita `float`/`char`; `float(x)` aceita
   `int`; `char(x)` aceita `int` em `[0, 127]` (ASCII, D-23). `bool(x)` não faz
   parte da semântica do livro e é rejeitada com mensagem clara (ver D-07).
7. Em CLite-OO, `new C(args)` tem tipo `C` e exige construtor existente com
   aridade e tipos compatíveis (E3113). Construtor tem o nome da classe, não
   possui retorno, não sofre overload/override e a superclasse usa `super()`
   implícito sem argumentos (E3111, E3112, E3114–E3116).
8. `S` é atribuível a `T` quando `S == T` ou `S` é subclasse de `T`
   (E3108); `this` só existe em método ou construtor (E3109).
9. Acesso `e.f` exige campo visível no tipo estático (E3106). Chamada exige
   método visível, aridade correta e argumentos atribuíveis aos parâmetros
   (E3107); chamada sem receptor só existe dentro de método.
10. Override exige parâmetros idênticos e retorno igual ou covariante (E3105).
    Campos e métodos locais têm nomes únicos; locais/parâmetros não ocultam
    campos visíveis.
11. Em método `void`, `return` não recebe expressão; em método não `void`, recebe
     expressão atribuível ao retorno. `main` não retorna valor. Incompatibilidade
      produz E3110; retorno não garantido em método não-`void` é E3110 na análise;
      E4103 protege a execução quando a análise é omitida.

## 8. Semântica (resumo das regras A.1–A.12)

- O estado inicial tem todas as variáveis e posições de array com `undef` do seu tipo.
- Usar `undef` em qualquer operação torna o programa **sem significado**; nosso
  interpretador aborta com erro de execução `E4001`.
- `int / int` trunca em direção a zero; divisão por zero é erro `E4002`.
- Aritmética `float` segue IEEE 754.
- `&&` e `||` têm curto-circuito: `a && b ≡ if a then b else false`.
- Relacionais produzem `bool`; `false < true`.
- Arrays: índice fora de `[0, tamanho)` é erro `E4003`.
- Conversões: `char(n)` com `n` fora de `[0, 127]` é erro `E4004` na conversão.
- `=` é atribuição, `==` é igualdade. Confundir os dois gera erro sintático,
  não comportamento silencioso.
- `new C(args)` cria uma instância com campos próprios e herdados inicializados
  como `undef`; executa construtores de superclasse por `super()` implícito e
  depois o construtor de `C`; ler um campo indefinido produz `E4102`.
- Objetos têm identidade: atribuir uma referência copia o alias, e uma escrita
  em campo é observável por todos os aliases.
- Métodos executam em um frame com parâmetros, locais e `this`. `return` encerra
  a chamada; método não-`void` que chega ao fim produz `E4103`. A chamada usa a
  classe dinâmica da instância: o override mais específico vence e, se ausente,
  a busca sobe pelos ancestrais. Um upcast não altera a instância; chamar método
  em objeto `undef` produz `E4101`.
- Os programas `examples/oo/override.clite`, `polimorfismo.clite` e
  `heranca_campos.clite` demonstram essas regras; as saídas esperadas ficam em
  `tests/conformance/`.

## 9. O que o núcleo **não** tem

No núcleo v1 não há funções de topo, entrada/saída, `for`, `do/while`, `break`,
strings, ponteiros, `null`, escopo de bloco, conversões implícitas, `switch`,
`const` ou tipos definidos pelo usuário. A extensão OO implementada acrescenta
`class`, métodos (inclusive `return`), campos, `this`, `new` e despacho de
métodos; essas construções aparecem na gramática da seção 3 e nos exemplos de
`docs/02`. Novas construções além desse conjunto exigem ticket e atualização
deste documento.

## 10. Lacunas da definição do livro e como as resolvemos

| Tema | Lacuna no livro | Decisão do projeto |
| --- | --- | --- |
| `%` | aparece na gramática, mas não nas regras de significado | resto inteiro com sinal do dividendo; proibido em `float` |
| `bool(x)` | `Primário` aceita qualquer `Tipo ( … )` | rejeitado com `E3007` |
| `undef` | “sem significado” | erro de execução `E4001` |
| divisão por zero | não tratada | erro de execução `E4002` |
| ordem de avaliação | não definida | esquerda → direita, exceto curto-circuito |
| `5.` / `.5` | proibidos pela gramática | erro léxico `E1001` |
| `'` como literal | a aspa é ASCII imprimível, mas não há escape | a aspa simples não pode ser um literal de caractere |
| comentários | fora da gramática | `//` até o fim da linha |

O racional completo, com alternativas descartadas, está em
[`05-decisoes.md`](05-decisoes.md).

## 11. Para estudar

- Tucker e Noonan, cap. 2 (2.3–2.6): sintaxe, tokens, árvores de análise.
- Tucker e Noonan, cap. 3: análise descendente recursiva.
- Tucker e Noonan, cap. 6: sistema de tipos de CLite.
- Tucker e Noonan, cap. 8: semântica operacional.
- Tucker e Noonan, Apêndice A: definição completa.
- *Compiladores*, cap. 1: o que é um front-end.
- *Compiladores*, cap. 2 e Apêndice A: lexer, parser e classes de AST.

## 12. Governança da gramática (v1 → v2)

**Regra.** `docs/01` descreve a gramática **implementada na `main`**; `docs/02`
descreve o **desenho-alvo** da v2 e o racional. No mesmo PR de cada ticket de
OO, as seções afetadas de `docs/01` são atualizadas para refletir exatamente o
que o parser passou a aceitar. Documento e código nunca entram separados.

| Ticket | Atualização obrigatória em `docs/01` |
| --- | --- |
| `docs: 026` | criar esta seção e a regra de atualização por ticket; nenhuma produção nova |
| `feat: 027` | §3 (gramática concreta): `class`, `extends`, membros, `new`, `this`, `return`, `print` |
| `feat: 028` | §6 (sintaxe abstrata): nós de classe, membro, acesso e chamada |
| `feat: 029` | §3 e §6: `new`, campo, `this` e chamada; §8: modelo de objetos |
| `feat: 030` | §7 (tipos): subtipagem, override, `this`, `return` |
| `feat: 031` | §8 (semântica): despacho dinâmico e busca na hierarquia |
| `feat: 032` | §3 e §8: exemplo OO e gramática final da v2 |
| `feat: 033` | §3/§6: corrigir divergência entre AST exibida e gramática |
| `feat: 039` | revisão de `docs/02`, decisões e testes; nenhuma produção OO entra em `docs/01` antes do parser |
| `docs: 034` | revisão integral: manual, gramática e comportamento |
| `chore: 035` | congelar a gramática da release 1.0.0 |
| `chore: 036` | auditoria `docs/01` × parser, sem divergência |

**Checklist de cada ticket OO**

- [ ] A produção nova está no bloco EBNF de §3, na posição correta.
- [ ] A sintaxe abstrata correspondente está em §6.
- [ ] As regras de tipo novas estão em §7, com código de erro.
- [ ] A semântica nova está em §8.
- [ ] Um programa de `examples/oo/` exercita a construção.
- [ ] `docs/02` continua sendo o desenho-alvo; divergência entre os dois é
      registrada como decisão, não escondida.

Quando a v2 estiver completa, `docs/01` passa a ser a referência única da
linguagem e `docs/02` fica como histórico do desenho e das alternativas.

### Escopos OO consolidados

Parâmetros e locais pertencem ao método/construtor e não enxergam as variáveis
de `main`. Um nome simples resolve primeiro nesse ambiente e depois nos campos
visíveis da classe; `this.campo` acessa explicitamente o mesmo campo. Nomes
duplicados ou locais/parâmetros que ocultam campos produzem `E3002`.

Arrays locais de métodos/construtores e campos primitivos são acessados pelo
nome simples (`v[i]`) no respectivo ambiente. Campos-array não são valores
escalares (`obj.v` é E3009); `obj.v[i]` não pertence à gramática. Declaradores
de array com tipo de classe são rejeitados pelo parser com `E2001`.

### Contratos de chamadas consolidados

`int → float` e `char → int` são aplicados em argumentos e retornos atribuíveis.
Override exige igualdade dos retornos primitivos/void; covariância somente
entre classes. Tipo de classe inexistente é `E3117`; chamada `void` usada como
valor é `E3118` (como comando, é válida). Relacionais aceitam apenas primitivos.
`return;` encerra main normalmente; `return valor;` em main é `E3110`.

Chamadas também são comandos com receptores explícitos ou compostos:
`this.m();`, `obj.campo.m();` e `(obj).m();`. Um resultado de chamada não é
alvo de atribuição. A gramática permite um único unário sem parênteses;
`--x`/`!!b` são E2001, enquanto `-(-x)`/`!(!b)` são válidos. Declarar tipo de
retorno em construtor é E3114 e chamar um construtor fora de `new` é E3115.

### Impressão de objetos

`print(obj)` usa a classe dinâmica e campos na ordem base→derivada:
`C{ campo=valor, outro=undef }`. Classe vazia produz `C{}`; arrays de campos
usam `[valor, undef]`. Uma referência que fecha um ciclo é `C{...}`; aliases
sem ciclo são expandidos normalmente. Não há endereços de memória na saída.
