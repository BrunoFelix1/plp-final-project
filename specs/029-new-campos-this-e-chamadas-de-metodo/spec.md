# Spec: campos, `this` e chamadas de método
**Objetivo:** executar o subconjunto OO representado pela AST, com objetos por referência e métodos sem despacho dinâmico.

| Critério | Verificação |
|---|---|
| `new C(args)` executa construtores e inicializa campos próprios/herdados | objeto contém `undef` antes do corpo; leitura dá E4102 |
| acesso e escrita de campo | mudança observável por aliases |
| `this` e chamadas | frame com parâmetros, locais e receptor |
| retorno | `return` captura valor; fim sem retorno dá E4103 |

**Fora:** despacho dinâmico (#31), overload, `super(...)` explícito e checagem OO completa (#30).
**Riscos:** aliasing, ordem de avaliação e propagação de `undef`.
**Referências:** docs/01 §§3, 6, 8; docs/06 §4; Tucker e Noonan, cap. 2, Apêndice A.
