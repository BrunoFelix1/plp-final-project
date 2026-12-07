# Roteiro de demonstração da release v1.0.0

Este roteiro apresenta o front-end completo e termina em menos de cinco
minutos. Execute na raiz do repositório após `uv sync`.

## 1. Identidade e qualidade

```bash
uv run clite --version
make check
make magic
git diff --check
```

A primeira saída deve ser `clite 1.0.0`; os três gates devem terminar com
sucesso.

## 2. Fluxo do núcleo

```bash
uv run clite run examples/nucleo/ola.clite
uv run clite parse examples/nucleo/ola.clite
uv run clite check examples/nucleo/ola.clite
```

O primeiro comando executa o programa; `parse` mostra a AST e `check` valida
tipos e nomes sem executar.

## 3. Léxico e orientação a objetos

```bash
uv run clite tokens examples/lexico/basico.clite
uv run clite run examples/oo/heranca_campos.clite
uv run clite run examples/oo/override.clite
uv run clite run examples/oo/polimorfismo.clite
uv run clite run examples/oo/construtores.clite
```

Os quatro últimos comandos demonstram herança, override, despacho dinâmico e
construtores. As saídas são `15/15`, `1/1/4`, `1/2/0` e `4`, respectivamente. Os
arquivos `examples/lexico/erro_*.clite` são casos inválidos intencionais e
devem ser conferidos com `clite tokens`, esperando diagnóstico não-zero.

## 4. Verificação completa dos exemplos

```bash
uv run pytest -m conformance -q
for arquivo in examples/nucleo/*.clite examples/oo/*.clite; do
  uv run clite check "$arquivo" || exit 1
  uv run clite run "$arquivo" >/dev/null || exit 1
done
```

O loop cobre todos os exemplos executáveis do núcleo e de OO; exemplos
lexicais de erro são excluídos porque seu comportamento esperado é falhar.

## 5. Tag e GitHub Release (pós-merge)

Não crie a tag nesta branch antes da aprovação. Depois de o PR ser mesclado na
branch de destino, reproduza:

```bash
git switch main
git pull --ff-only origin main
make check && make magic
uv run clite --version
git tag -a v1.0.0 -m "release: CLite v1.0.0"
git push origin v1.0.0
gh release create v1.0.0 --title "CLite v1.0.0" --notes-file CHANGELOG.md
```

A release deve apontar para o commit validado da `main` e citar `docs/01` como a
gramática congelada.
