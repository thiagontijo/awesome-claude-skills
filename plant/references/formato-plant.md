# Formato de troca com o app PLANT e o Lance

Tirado do código do PLANT (`lance.rs`, aba Lance). O app importa uma lista JSON ou um objeto por linha (JSON Lines).

Um objeto por item de escopo:

```json
{
  "label": "Drywall 5/8\" Type X, walls (partition type A)",
  "code": "DW-01",
  "why": "marca: USG; modelo: Sheetrock Firecode X 5/8; seção: 09 29 00; inclui: hang, tape, finish Level 4",
  "source": "quantidade: medido A1.1 e A1.2 (cotas impressas), conferência dupla 0,4%; material: tabela de custos da empresa",
  "unit": "sf",
  "qty": 4218.5,
  "price": 3.85,
  "hours": 0.0312,
  "rate": 38.0,
  "material": 0.9125,
  "crew": null,
  "market": { "low": 3.10, "avg": 3.60, "high": 4.25 }
}
```

| Campo | O que é |
|---|---|
| `label` | Nome do item (inglês, como vai para a proposta). |
| `code` | Código do item (DW-01, PT-01…). |
| `why` | Especificação: marca, modelo, seção da spec, o que está incluído. |
| `source` | De onde veio cada número (folha, cota, tabela, regra). |
| `unit` | `sf`, `lf`, `sy` ou `ea`. |
| `qty` | Quantidade **líquida** (sem perda). |
| `price` | Preço sugerido por unidade (4 casas). |
| `hours` | Horas de mão de obra **por unidade** da quantidade líquida (4 casas). |
| `rate` | Taxa por hora. |
| `material` | Material **por unidade líquida, com a perda já dentro** (4 casas). |
| `crew` | Preço por unidade cobrado pela equipe, quando a mão de obra é por unidade (aí `hours` fica `null`). |
| `market` | Mercado por unidade: `low`, `avg`, `high`. Só com fonte e data no `source`. |

Regras:
- Sem dado = `null`. Nunca zero no lugar de sem dado.
- `material` por unidade = custo total de material (quantidade com perda × preço) ÷ quantidade líquida.
- Ao importar, o PLANT zera perda, equipamento e viagem do item (já vêm dentro de material e mão de obra) e marca os números como "importado de … (Lance)".
- O pacote (ofício) é escolhido no PLANT na hora de importar.
