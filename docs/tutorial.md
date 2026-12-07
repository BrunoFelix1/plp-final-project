# Tutorial: do clone ao primeiro programa CLite

Este roteiro assume Linux, macOS ou Windows com Git Bash/WSL. No Windows sem
`make`, use os comandos `uv run` indicados no README. O interpretador exige
Python 3.12+, instalado e gerenciado pelo [`uv`](https://docs.astral.sh/uv/).

## 1. Obter e preparar o projeto

```bash
git clone https://github.com/BrunoFelix1/plp-final-project.git
cd plp-final-project
uv sync
```

Confira a instalação:

```bash
uv --version
uv run clite --help
```

A ajuda deve listar `tokens`, `parse`, `check` e `run`.

## 2. Escrever um programa

Crie `ola.clite`:

```c
int main() {
    int numero;
    numero = 2 + 3 * 4;
    print(numero);
}
```

Execute o fluxo completo:

```bash
uv run clite run ola.clite
```

Saída real observada:

```text
14
```

O `run` faz léxico, parsing, checagem semântica e execução, imprimindo o valor
produzido. `tokens` permite estudar o lexer. Os subcomandos `parse` e `check`
existem na ajuda: `parse` mostra a AST e `check` valida o programa sem
executá-lo; ambos podem ser usados como etapas de validação.

## 3. Exercitar tipos, arrays e controle

Crie `notas.clite`:

```c
int main() {
    int i, valores[3];
    i = 0;
    while (i < 3) {
        valores[i] = i * 10;
        i = i + 1;
    }
    if (valores[1] == 10) print('S'); else print('N');
}
```

```bash
uv run clite run notas.clite
```

Saída:

```text
S
```

O índice `i` percorre `0`, `1`, `2`; `valores[3]` estaria fora do limite.
Uma condição deve ser booleana: `if (1)` é erro de tipo. Para misturar
`int` e `float` numa expressão, use conversão explícita, como
`float(i) + 0.5`.

## 4. Ver um erro e corrigi-lo

Este programa lê uma variável antes de atribuir valor:

```c
int main() {
    int valor;
    print(valor);
}
```

```bash
uv run clite run erro.clite
```

Saída de erro observada:

```text
erro E4001 (linha 3, coluna 11): variável 'valor' usada sem valor (undef)
```

A correção é atribuir `valor` antes do `print`. Erros lexicais (`E1xxx`),
sintáticos (`E2xxx`) e semânticos (`E3xxx`) são encontrados antes da execução;
erros de execução (`E4xxx`) aparecem quando a operação problemática é
avaliada. Consulte o [manual](manual.md#5-diagnósticos-e-fases) e
[`docs/06`](06-casos-dificeis.md) para a tabela de bordas.

## 5. Validar o repositório

Na raiz do projeto, rode o mesmo conjunto usado no CI:

```bash
make check
```

Para Windows sem `make`:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src
uv run pytest
```

Comandos adicionais de qualidade:

```bash
make magic
git diff --check
```

Os exemplos de CLite em `tests/conformance/` são executados com
`uv run pytest -m conformance`. A extensão OO implementada também pode ser
executada diretamente:

```bash
uv run clite run examples/oo/polimorfismo.clite
```

Para o roteiro completo da release, incluindo herança e override, consulte
[`demo.md`](demo.md).

## 6. Escrever uma classe

Crie `contador.clite`:

```c
class Contador {
    int valor;
    Contador(int inicial) { valor = inicial; }
    int proximo() { valor = valor + 1; return valor; }
}
int main() {
    Contador contador;
    contador = new Contador(4);
    print(contador.proximo());
    print(contador);
}
```

`uv run clite check contador.clite` valida sem executar. Com
`uv run clite run contador.clite`, a saída é:

```text
5
Contador{ valor=5 }
```

O construtor inicializa a instância; o método altera seu campo; a impressão
mostra o estado do mesmo objeto. Parâmetros/locais não enxergam variáveis de
`main`, e duas variáveis podem compartilhar a mesma instância por atribuição.
