# Specification Quality Checklist: Arrays

**Purpose**: validar a spec antes do plano · **Created**: 2026-12-01 · **Feature**: [spec.md](../spec.md)

## Content Quality

- [x] Sem detalhes de implementação (linguagem, classes, APIs)
- [x] Focada no valor para quem executa o programa
- [x] Legível para quem está aprendendo (seção Conceito)
- [x] Seções obrigatórias completas

## Requirement Completeness

- [x] Nenhum `[NEEDS CLARIFICATION]` restante
- [x] Requisitos testáveis e sem ambiguidade (FR-001–FR-007)
- [x] Critérios de sucesso mensuráveis (SC-001–SC-003)
- [x] Critérios sem detalhe de implementação (códigos de erro são contrato do projeto, D-12)
- [x] Cenários de aceite definidos (US1–US3)
- [x] Casos de borda identificados (limites, undef, tamanho 0, ordem de avaliação)
- [x] Escopo delimitado (Fora de escopo)
- [x] Dependências e premissas identificadas (#13, #14, #16 na `main`)

## Feature Readiness

- [x] Todo FR tem cenário de aceite correspondente
- [x] Cenários cobrem os fluxos principais (declaração, leitura, escrita, limites, tipo)
- [x] Atende aos critérios do ticket #18 (SC-001, SC-002)
- [x] Nenhum detalhe de implementação vaza para a spec

## Notes

- 16/16 itens atendidos. O comportamento de `int v[0];` foi fixado na spec
  (array vazio, todo acesso `E4003`) para não deixar ambiguidade no plano.
