# Quickstart de validação

```bash
uv sync
cat > /tmp/ola.clite <<'EOF'
int main() { print(2 + 3 * 4); }
EOF
uv run clite run /tmp/ola.clite
```

Saída esperada:

```text
14
```

Depois, executar `make check`, `make magic` e `git diff --check` na raiz.
