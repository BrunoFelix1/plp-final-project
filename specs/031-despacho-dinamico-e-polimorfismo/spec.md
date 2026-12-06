# Spec: despacho dinâmico e polimorfismo
**Objetivo:** chamadas de método devem respeitar a classe concreta do objeto, preservando polimorfismo após upcast.

| Critério | Verificação |
|---|---|
| override vence | subclasse retornada por referência base produz resultado próprio |
| herança | método ausente na subclasse é encontrado no ancestral |
| upcast | atribuir subclasse a variável base não muda despacho |
| undef | receptor não inicializado produz E4101 |

**Fora:** `super`, overload, alteração de AST ou novas regras de tipos.
**Riscos:** aliasing, ordem de avaliação e hierarquias profundas.
**Referências:** docs/01 §8; docs/02; docs/06 §4; Tucker e Noonan, cap. 2, §8.
