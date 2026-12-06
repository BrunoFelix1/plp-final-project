# Modelo de dados

Não há entidades de domínio novas. O gate é uma configuração de execução:

| Elemento | Valor |
| --- | --- |
| Métrica | cobertura de linhas e branches de `src/clite` |
| Limiar | 85% total |
| Entradas | código-fonte, testes e configuração pytest-cov |
| Saída | status zero se aprovado; não zero se abaixo do limiar |
