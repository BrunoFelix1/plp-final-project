# Decisões de projeto (ADRs resumidos)

> Cada decisão tem: contexto, escolha, alternativas e consequência.
> **Status:** todas as decisões D-01 a D-23 foram aceitas pelo mantenedor. Esta
> revisão do ticket #25 distingue decisão aceita de regra já implementada: uma
> decisão marcada como v2 continua sendo desenho-alvo, não requisito da v1.
> Revisões futuras exigem um novo `D-NN` ou emenda à constituição, com
> justificativa.

## Índice

| ID | Decisão | Escolha | Status |
| --- | --- | --- | --- |
| D-01 | Palavras-chave | inglês (`if`, `else`, `while`, `true`, `false`) | Aceita |
| D-02 | Estrutura da AST | dados puros + visitantes | Aceita |
| D-03 | Palavras reservadas da v2 | reservadas desde a v1 | Aceita |
| D-04 | Observabilidade | instrução `print(expr);` | Aceita |
| D-05 | Stack | Python 3.12 + uv + pytest + ruff + mypy | Aceita |
| D-06 | Escopo | único (sem escopo de bloco) | Aceita |
| D-07 | Conversão `bool(x)` | rejeitada | Aceita |
| D-08 | Operador `%` | resto inteiro, proibido em float | Aceita |
| D-09 | Objetos | referência; campos `undef` | Aceita · v2 |
| D-10 | Construtores | fora de escopo | Aceita · v2 |
| D-11 | Arrays | só primitivos, tamanho literal | Aceita |
| D-12 | Erros | léxico/sintático param; tipos acumulam | Aceita |
| D-13 | Board | GitHub Projects v2 por usuário, vinculado ao repo | Aceita |
| D-14 | Licença | MIT | Aceita |
| D-15 | Funções de topo (A.5) | fora de escopo | Aceita · v1 fora de escopo |
| D-16 | Anotação de tipo | mapa, sem mutar a AST | Aceita |
| D-17 | Uso incorreto de array | `E3009` | Aceita |
| D-18 | Conversão com operando inválido | `E3006` | Aceita |
| D-19 | `float` recebe `int` | alargamento só na atribuição | Aceita |
| D-20 | Divisão `float` por zero | `E4002` | Aceita |
| D-21 | Array de tamanho zero | vazio; todo acesso `E4003` | Aceita |
| D-22 | Recuperação sintática | modo pânico até `--max-errors` (padrão 1) | Aceita |
| D-23 | Faixa de `char(n)` | ASCII `[0, 127]`; fora é `E4004` | Aceita |
| D-24 | Construtores OO | explícitos, um por classe, sem `super(...)` | Aceita |

---

## Revisão de lacunas do ticket #25

Legenda: **Aceita** = escolha aprovada; **v1** = regra implementada ou fora do
núcleo; **v2** = desenho aceito, ainda não implementado; **Pendente** = exige
confirmação humana antes de virar regra. Nenhuma decisão abaixo foi alterada.

| Decisões | Estado nesta revisão | Evidência / próxima ação |
| --- | --- | --- |
| D-01–D-08 | Aceitas · v1 | `docs/01` e testes do lexer/parser/semantic |
| D-09–D-10 | Aceitas · v2 | desenho em `docs/02`; #29 e #30 |
| D-11–D-12 | Aceitas · v1 | arrays e política de erros; #18 e #19 |
| D-13–D-14 | Aceitas · projeto | board e licença; confirmação só se o mantenedor mudar o contexto |
| D-15 | Aceita · v1 fora de escopo | sem funções de topo; desenho OO segue `docs/02` |
| D-16–D-23 | Aceitas · v1 | `docs/01`, `docs/06` e testes dos tickets correspondentes |

**Conclusão:** não há decisão semanticamente pendente na v1. As pendências
restantes são de implementação/documentação OO e estão registradas em
`docs/06` com os tickets #26–#32 e #34; não se cria D-24 neste relatório.

---

## D-01 · Palavras-chave em inglês

**Contexto.** A tradução brasileira de Tucker e Noonan substitui palavras-chave
por `se`, `senão`, `enquanto`, `verdadeiro`, `falso` na Figura 2.7, mas a
listagem de tokens da Seção 2.3.1 e o Apêndice A usam `if`, `else`, `while`,
`true`, `false`. A tradução é inconsistente consigo mesma.

**Escolha.** Implementar o conjunto lexical da Seção 2.3.1 / Apêndice A:
`bool char else false float if int main true while`. A gramática em
`docs/01-linguagem-clite.md` já está nessa forma.

**Alternativas.** (a) traduzir tudo para português — fica mais distante do
código-fonte do livro e de C; (b) aceitar as duas formas — duplica reservadas e
cria ambiguidade de mensagens.

**Consequência.** Programas do livro que usam `se`/`enquanto` precisam de
tradução. É um exercício de 1 minuto e reforça a diferença entre léxico e
semântica.

---

## D-02 · AST como dados + visitantes

**Contexto.** O Apêndice A coloca `check` e `gen` em cada nó (abordagem
orientada a objeto). Um interpretador em Python pode fazer o mesmo com
`dataclasses` + métodos ou separar as fases em visitantes.

**Escolha.** Nós são `dataclass` imutáveis, sem lógica. `TypeChecker` e
`Evaluator` são visitantes. A AST carrega `line`/`column`.

**Por quê.** Fases testáveis isoladamente; adicionar um nó não obriga a mexer em
duas fases no mesmo arquivo; o paralelismo entre tickets fica trivial.

**Alternativa descartada.** Métodos `check`/`eval` nos nós: mais fiel ao livro,
porém mistura responsabilidades e dificulta que duas pessoas trabalhem em
léxico/parser e tipos ao mesmo tempo.

---

## D-03 · Reservar as palavras da v2 desde a v1

**Contexto.** A extensão OO adiciona `class`, `extends`, `new`, `this`,
`return`, `void` e `print`. Se elas forem identificadores válidos na v1, todo
programa que as use quebra na v2.

**Escolha.** Já na v1, essas palavras são reservadas e produzem erro léxico se
usadas como nome. A tabela de reservadas é única e testada.

**Alternativa.** Reservar só na v2 e aceitar a quebra — didaticamente mostra
evolução de linguagem, mas custa retrabalho nos testes de conformidade.

**Consequência.** O lexer da v1 conhece palavras que o parser ainda não usa. É
uma dívida pequena e documentada; o teste `test_reserved_words` cobre a lista.

---

## D-04 · `print(expr);` como instrução nativa

**Contexto.** CLite não tem entrada/saída. Sem saída, é impossível demonstrar
polimorfismo ou comparar programas de conformidade de forma legível.

**Escolha.** Adicionar a instrução `print(Expressão);`, fora da gramática de
Tucker, tratada como extensão de observabilidade. Ela aceita qualquer tipo e
imprime uma linha. Não é função: não retorna valor.

**Alternativas.** (a) CLI imprime o estado final (`--dump-state`) — insuficiente
para laços e chamadas; (b) comparar apenas estado interno nos testes — não
serve para demonstração em sala; (c) `assert` embutido — menos didático.

**Consequência.** O interpretador não é 100% CLite puro. Isso fica explícito no
manual e nos programas de exemplo. Um teste garante que `print` não pode ser
usada como expressão.

---

## D-05 · Stack

**Escolha.** Python 3.12+, `uv` para ambiente e lock, `pytest` (+ `pytest-cov`,
`hypothesis`), `ruff` (lint + format), `mypy --strict` em `src`, `pre-commit`,
GitHub Actions. Zero dependências de runtime.

**Por quê.** Tudo open source, rápido de instalar, padrão de mercado e sem
distrair do objetivo (a linguagem). Nenhuma biblioteca de parser: o parser é
escrito à mão, porque é ele que precisamos entender.

---

## D-06 · Escopo único

**Escolha.** Blocos não criam escopo, como no Apêndice A.3: todas as variáveis
de `main` pertencem a um único mapa; em métodos, parâmetros e locais formam o
escopo do método.

**Consequência.** `int main() { int x; { int x; } }` é erro de duplicidade —
diferente de C. Documentado e testado.

---

## D-07 · `bool(x)` rejeitado

A gramática permite `Tipo ( Expressão )` para qualquer tipo, mas as regras de
significado só definem `int`, `float` e `char`. Implementar `bool()` inventaria
semântica (0 = falso?) e contraria a decisão de CLite de não ter verdade
“truthy”. Erro `E3007` com mensagem explícita.

---

## D-08 · `%`

A gramática inclui `%`, mas as regras A.8 não o descrevem. Escolha: resto da
divisão inteira com sinal do dividendo (como C/Java) e erro de tipo se algum
operando for `float`. Documentado em `docs/01` §4 e testado.

---

## D-09 · Objetos por referência

Atribuir um objeto copia a referência; duas variáveis podem apontar para o mesmo
objeto. Campos nascem `undef`; ler antes de atribuir é `E4102`. Não há `null`.

**Alternativa descartada.** Copiar o objeto na atribuição (value semantics):
torna polimorfismo e aliasing irrelevantes e é menos parecido com Java, que é a
referência mental dos alunos.

---

## D-10 · Sem construtores (histórica)

`new C()` não executa código do usuário. O programa inicializa campos
explicitamente. Construtores exigem resolução de chamada, `super` implícito,
ordem de inicialização e novas regras de tipo — escopo grande para o prazo.

**Status.** Esta decisão foi superada por D-24 após a revisão do professor. A
alternativa e o racional permanecem registrados para explicar a mudança.

**Alternativa.** Um “construtor padrão” que zera campos: descartado, porque
`undef` é parte do ensino de semântica.

---

## D-11 · Arrays

- tamanho é literal inteiro positivo (`int v[10];`);
- só arrays de tipos primitivos;
- acesso `v[i]` e atribuição `v[i] = x;` apenas com o nome do array;
- índice fora de faixa é erro de execução;
- não há arrays multidimensionais nem `length`.

---

## D-12 · Política de erros

Léxico e sintático param na primeira falha; o checker acumula erros de tipo;
execução para no primeiro erro. Toda mensagem sai como
`erro E<NNNN> (linha L, coluna C): texto`, sem stack trace.

---

## D-13 · Board

GitHub Projects v2 no nível do usuário `BrunoFelix1`, vinculado ao repositório
`BrunoFelix1/plp-final-project`. Colunas: Backlog, To Do, In Progress, In Review,
Ready for QA, In QA, Released. O campo nativo `Status` é reconfigurado.

**Alternativa.** Project no nível da organização: o repositório é de usuário, não
de organização; um project de repositório não existe no Projects v2.

---

## D-14 · Licença MIT

Projeto acadêmico e aberto. MIT permite reuso em portfólio e em sala. Se a
disciplina exigir outra licença ou nenhuma, é uma linha para trocar.

---

## D-15 · Funções de topo e globais (A.5)

O Apêndice A.5 acrescenta funções e variáveis globais, mas o pedido do projeto é
OO. Métodos cobrem chamada, parâmetros, retorno e escopo. Funções de topo
ficariam como segundo mecanismo de chamada, com regras de unicidade e escopo
adicionais, sem contribuir para o objetivo de OO.

**Consequência.** `return` existe apenas dentro de métodos; `main` é `int` mas
não retorna valor (compatível com o núcleo).

---

## D-16 — Anotação de tipo por mapa, sem mutar a AST

`docs/03` §4.3 pedia a "mesma AST anotada com `static_type`", mas os nós são
`frozen` e D-02 mantém comportamento fora dos dados. O `TypeChecker` expõe
`annotations: dict[Expression, CliteType]` e devolve o tipo de cada nó; a chave
estrutural é segura porque o tipo é função da estrutura e da tabela.

**Alternativas.** Campo `static_type` nos nove nós, reconstruindo a árvore com
`dataclasses.replace` (muda `__eq__`/`__hash__` e obriga copiar tudo);
wrapper `TypedExpression` (duplica a união `Expression`). Descartadas.

**Consequência.** Consumidores leem o mapa; `docs/03` §4.3 foi ajustado no
mesmo PR.

---

## D-17 — `E3009` para uso incorreto de array

`docs/06` §3 não cobria usar array sem índice (`v`) nem aplicar índice a uma
variável simples (`x[0]`). Sem essa regra o checker não conseguiria tipar
`VarRef`/`ArrayRef`. Código novo `E3009`, com mensagem explícita.

**Alternativas.** Reusar `E3004` (é erro de operador, não de acesso) ou `E3003`
(é erro de atribuição). Descartadas por confundirem categorias.

**Consequência.** Duas linhas novas em `docs/06` §3 e testes em
`tests/unit/semantic/test_expression_types.py`.

---

## D-18 — `E3006` para conversão com operando não aceito

`docs/01` §7.6 lista os operandos aceitos por `int(x)`, `float(x)` e `char(x)`,
mas não diz qual código usar quando o operando é de outro tipo (`int(true)`,
`int(1)`, `float(2.0)`). Usa-se `E3006` (operador unário/conversão com operando
de tipo inválido). `bool(x)` continua `E3007` (D-07).

**Alternativas.** `E3004` (é erro de operador binário) e um código novo (excesso
para um caso do mesmo tipo de falha). Descartadas.

**Consequência.** Linha nova em `docs/06` §3; teste em
`tests/unit/semantic/test_expression_types.py`.

---

## D-19 — `float` recebe `int` na atribuição (A.4.2c)

`docs/01` §7.2 listava `float ← float|int` e, na mesma regra, negava a promoção
(“use `float(x)`”); `docs/06` §3 e `docs/04` repetiam a negação. O ticket 014 e
a regra A.4.2(c) do Apêndice A aceitam `float x; x = 1;`. Vale a regra do livro:
alargamento `int → float` só na **atribuição**; em expressões mistas (`1 + 2.0`)
continua `E3004`, e `float ← bool` é `E3003`.

**Alternativas.** Manter a rejeição (contradiz o ticket e o livro). Descartada.

**Consequência.** `docs/01` §7.2, `docs/04` §7 e `docs/06` §3 alinhados no mesmo PR.

---

## D-20 — Divisão por zero em `float` também é `E4002`

`docs/01` §8 diz que divisão por zero é `E4002` e que a aritmética `float` segue
IEEE 754, que daria `inf` ou `nan` para `1.0 / 0.0`. As duas regras se cruzam no
divisor `0.0`. Vale uma regra única: `/` ou `%` com divisor zero, `int` ou
`float`, para a execução com `E4002` na posição do operador. CLite não tem como
testar `inf`/`nan`, então propagá-los só esconderia o erro.

**Alternativas.** Seguir o IEEE 754 (`inf`/`nan` silenciosos, sem literal para
compará-los). Descartada.

**Consequência.** Linha nova em `docs/06` §4; teste em
`tests/unit/interpreter/test_expression_eval.py` (ticket 015).

---

## D-21 — Array de tamanho zero

`docs/01` §6 e D-11 exigem tamanho **literal inteiro positivo**, mas o parser
aceita `int v[0];` (o `0` é `INT_LITERAL`) e não havia regra de tipo para
rejeitá-lo. A escolha é tratar o caso como array vazio: a declaração é válida,
`size == 0` e qualquer acesso (`v[0]`) cai em `E4003` na checagem de faixa. Não
há `E3xxx` novo nem mudança de gramática.

**Alternativas.** Rejeitar no checker com código novo (amplia o escopo do 018);
tratar `0` como erro sintático (o parser teria de conhecer valor, não só token).
Descartadas.

**Consequência.** Linha em `docs/06` §4; teste em
`tests/unit/interpreter/test_arrays.py`.

---

## D-22 — Recuperação sintática em modo pânico

D-12 manda o parser parar na primeira falha. Para relatar mais de um erro por
execução (Compiladores §4.4), o parser aceita `max_errors` (CLI: `--max-errors N`,
inteiro ≥ 1). O **padrão continua 1**, então D-12 vale sem a flag. Com `N > 1`, ao
falhar numa declaração ou num comando, descarta tokens até `;` (consumido), `}`,
EOF ou início de comando (declaração só sincroniza em `;`) e segue. Toda recuperação
consome ao menos um token, o que garante término. Erro na mesma posição não conta
duas vezes; erro léxico aborta tudo (o lexer não se recupera).

`parse_program()` levanta o primeiro erro e deixa a lista completa em
`Parser.errors`; assim os chamadores atuais não mudam.

**Alternativas.** Produções de erro na gramática (poluem `docs/01`); inserir um `;`
fantasma (esconde o defeito); recuperar dentro de expressões (erros em cascata).
Descartadas.

**Consequência.** Linhas novas em `docs/06` §2; testes em `tests/unit/test_errors.py`
(ticket 019).

---

## D-23 — Faixa de `char(n)`

`docs/01` §7.6 define `char(x)` com operando `int`, mas não fixava a faixa; o
avaliador chamava `chr(n)` e devolvia qualquer ponto de código (ou estourava
com `ValueError` para negativos). A escolha é ASCII completo, `[0, 127]`: cobre
imprimíveis e controles, com bordas simples de testar. A conversão pode produzir
controles como `char(10)` (nova linha); literais continuam limitados a caracteres
imprimíveis e não aceitam escapes (`docs/01` §4.3). Fora da faixa é `E4004` na
execução, na posição da conversão (política D-12, como `E4002`/`E4003`).

**Alternativas.** Somente imprimível 32–126 (limitaria a conversão e impediria
produzir controles como `char(10)`); faixa Unicode (ampliaria o domínio ASCII
adotado pela linguagem). Descartadas.

**Consequência.** Linhas em `docs/01` §7.6/§8 e `docs/06` §4; testes em
`tests/unit/interpreter/test_casts.py`.

---

## D-24 — Construtor explícito mínimo

**Contexto.** A revisão do professor identificou que objetos precisam de uma
operação de inicialização observável. A decisão D-10 excluía construtores, mas
`new` sem inicialização não representa esse requisito didático.

**Escolha.** Uma classe pode declarar no máximo um construtor cujo nome é igual
ao da classe. Ele recebe zero ou mais parâmetros, não possui tipo de retorno e
é chamado por `new C(args)`. Uma classe sem declaração possui construtor
implícito sem parâmetros. Não há overload, override ou `super(...)` explícito.
Uma superclasse é inicializada por `super()` implícito sem argumentos; por isso,
ela precisa ter construtor implícito ou construtor declarado sem parâmetros.

**Alternativas.** Encaminhar os argumentos de `new` para a superclasse acopla
assinaturas; inferir argumentos inventa valores; manter D-10 ignora a revisão.
Todas foram descartadas.

**Consequência.** A gramática OO ganha `DeclaraçãoConstrutor` e argumentos em
`new`; os erros E3111–E3116 cobrem nome, duplicidade, argumentos, retorno,
chamada indevida e superclasse sem construtor vazio. A constituição foi emendada
para incluir esse escopo mínimo; `docs/01` só muda quando o parser implementar a
construção.

---

## D-25 — Contratos da consolidação OO

**Contexto.** A execução dos exemplos não cobria falhas de escopo e tipos
reveladas pela auditoria. A consolidação preserva a OO básica sem ampliar
o conjunto de construções da linguagem.

**Escolha.** Métodos/construtores possuem ambientes próprios, sem acesso a
variáveis de main; nomes simples também resolvem campos. As coerções
atribuíveis `int → float` e `char → int` valem nas chamadas e nos retornos;
override primitivo exige igualdade e covariância vale somente entre classes.
`E3117` identifica tipo de classe inexistente; `E3118`, uso de resultado void.
`return;` encerra main e operadores relacionais permanecem primitivos.

Objetos imprimem sua classe dinâmica e campos em ordem base→derivada. O
marcador `Classe{...}` interrompe ciclos apenas no caminho atual, preservando
a observação de aliases não circulares. Campos indefinidos imprimem `undef`.

**Alternativas descartadas.** Tornar variáveis de main globais, restringir
argumentos para contornar a falta de coerções ou esconder ciclos com endereços
de memória mudaria os contratos didáticos.

**Consequência.** Regressões 041–045, diagnósticos e documentação passam a ser
verificados juntos; `docs/01` continua sendo a referência normativa.

---

## Registro de aceitação

Em **17/11/2026**, o mantenedor do projeto aceitou as decisões **D-01 a D-15**
como estavam descritas neste documento. Em **01/12/2026**, D-24 passou a reger
os construtores OO após a revisão do professor. Isso inclui, explicitamente:

| Decisão | Efeito prático |
| --- | --- |
| D-01 | palavras-chave em inglês (`if`, `else`, `while`, `true`, `false`) |
| D-03 | palavras da v2 reservadas já na v1 |
| D-04 | `print(expr);` como instrução nativa de observabilidade |
| D-10 | sem construtores definidos pelo usuário; superada por D-24 |
| D-14 | licença MIT |
| D-15 | sem funções de topo e variáveis globais do Apêndice A.5 |
| D-24 | construtor explícito mínimo e `super()` implícito sem argumentos |

A partir desta data, mudar qualquer uma delas exige:

1. um novo registro `D-NN` com contexto, alternativas e consequência; ou
2. uma emenda à constituição (`.specify/memory/constitution.md`), com
   justificativa no PR.

Os documentos de gramática (`docs/01` e `docs/02`) e os tickets que citam essas
decisões já estão alinhados com a versão aceita.
