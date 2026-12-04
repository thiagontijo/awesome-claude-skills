# Fórmulas de quantidade por ofício

As contas abaixo estão nas calculadoras de `scripts/medidas.py`. Use as calculadoras: elas arredondam para cima, separam a perda e mostram a conta.

**Regra:** a spec e a ficha do fabricante mandam. Os consumos marcados com ⚠️ são **regra de mercado**: use só se a spec não der o número, e marque a origem como `regra de mercado, confirmar na ficha`.

Unidades: sf (pé quadrado), lf (pé linear), sy (jarda quadrada = 9 sf), ea (unidade).

## Paredes (área de face)

```
área líquida de uma face = comprimento × altura − soma dos vãos (portas e janelas do schedule)
área a acabar = área líquida × número de faces que recebem o acabamento
```
- Altura: a do **tipo de parede** e do corte. "Até a laje" = altura de laje a laje. "6 in acima do forro" = altura do forro + 0,5 ft.
- Vãos: largura × altura do door/window schedule. Desconte todos os vãos que estão no schedule.

## Estrutura metálica (montante e guia)

```
montantes por parede = arredonda_para_cima(comprimento_ft × 12 ÷ espaçamento_in) + 1
  + 2 por vão (um montante de cada lado do vão)
  + 2 por canto ou encontro de paredes
guia (lf) = 2 × comprimento   (guia de baixo + guia de cima)
barras de guia = arredonda_para_cima(guia × (1 + perda) ÷ comprimento da barra)   (barra de 10 ft)
```
- Comprimento do montante: o tamanho comercial logo **acima** da altura da parede (8, 9, 10, 12, 14, 16, 20 ft). Acima disso, emenda conforme detalhe.
- Perda de montante e guia: 5% (a calculadora usa esse padrão).
- Bitola, largura (1-5/8", 2-1/2", 3-5/8", 6") e espaçamento (16" ou 24" o.c.) vêm do tipo de parede.

## Drywall (gesso)

```
área com perda = área a acabar × camadas × (1 + perda)
chapas = arredonda_para_cima(área com perda ÷ área da chapa)
  4×8 = 32 sf · 4×9 = 36 sf · 4×10 = 40 sf · 4×12 = 48 sf
```
- Perda: 10% em parede reta. 12 a 15% em ambientes pequenos, recortados ou com muitas aberturas.
- Escolha a chapa pela altura da parede (parede de 10 ft → chapa de 10 ft em pé, ou 12 ft deitada; anote a escolha).
- Gesso em forro entra separado (área do RCP), com o tipo de chapa da spec.
- ⚠️ Fita: cerca de 370 lf por 1.000 sf de chapa.
- ⚠️ Massa pronta (all-purpose): cerca de 140 lb por 1.000 sf (≈ 2,3 baldes de 61,7 lb). Nível de acabamento acima de 4 consome mais.
- ⚠️ Parafuso: cerca de 1 parafuso por sf de chapa em parede com montante a 16" (≈ 1.000 por 1.000 sf).
- Cantoneira (corner bead): soma das quinas externas (lf), barra de 8 ou 10 ft.

## Isolamento

```
área = área líquida de UMA face das paredes que levam isolamento (ou área do forro)
pacotes = arredonda_para_cima(área × (1 + perda) ÷ cobertura do pacote)
```
- Cobertura do pacote: a do fabricante para aquela espessura e largura (está na embalagem e na ficha). Perda 5%.

## Tinta

```
galões = arredonda_para_cima(área × demãos ÷ rendimento × (1 + perda))
```
- ⚠️ Rendimento: 350 sf por galão por demão em parede lisa (a ficha do produto manda; varia de 250 a 400).
- Primer em gesso novo conta como uma demão separada, com o rendimento do primer.
- Perda 5 a 10%. Balde de 5 galões só quando a quantidade fecha.

## Forro modular (ACT)

```
placas = arredonda_para_cima(área × (1 + perda) ÷ área da placa)   (2×2 = 4 sf · 2×4 = 8 sf)
caixas = arredonda_para_cima(placas ÷ placas por caixa)
perfil principal (lf) = área ÷ 4         (principais a cada 4 ft)
  barras = arredonda_para_cima(lf × (1 + perda) ÷ 12)   (barra de 12 ft)
travessa de 4 ft (ea) = área ÷ 8        (a cada 2 ft entre as principais)
travessa de 2 ft (ea) = área ÷ 8        (só no módulo 2×2)
cantoneira de borda (lf) = perímetro de cada ambiente
  barras = arredonda_para_cima(lf × (1 + perda) ÷ 10)   (barra de 10 ft)
pendurais (ea) = área ÷ 16              (um a cada 4 ft ao longo da principal)
```
- Perda de placa: 5% em ambiente retangular grande, até 10% em ambiente recortado. Perfis: 5%.
- Placas por caixa: a do fabricante (ex.: 16 placas 2×2 por caixa é comum, confira).

## Piso

- **LVT / vinílico em régua ou placa:** área × (1 + 5 a 10%) ÷ sf por caixa → caixas.
- **Carpete em placa:** área × (1 + 3 a 5%) ÷ sf por caixa.
- **Carpete em rolo (broadloom, rolo de 12 ft):** área ÷ 9 = sy líquido; perda 10 a 15% pela emenda e pelo sentido do rolo. Ambiente com largura que não fecha em 12 ft perde mais: desenhe as faixas.
- **Porcelanato / cerâmica:** área × (1 + 10%) em assentamento reto; 15% em diagonal, espinha de peixe ou peça grande (≥ 24").
- ⚠️ Argamassa (saco de 50 lb): ~95 sf com desempenadeira 1/4×1/4; ~50 sf com 1/4×3/8 ou 1/2×1/2; ~35 a 40 sf em peça grande com dupla colagem. A ficha da argamassa manda.
- Rejunte: pela calculadora do fabricante (depende do tamanho da peça, da junta e da espessura). Não use regra genérica.

## Rodapé (vinílico / borracha)

```
lf = perímetro dos ambientes − larguras das portas
lf com perda = lf × (1 + 5%)
peças = arredonda_para_cima(lf com perda ÷ comprimento da peça)   (peça de 4 ft ou rolo de 120 ft)
```
- ⚠️ Cola: cerca de 1 galão para 150 a 200 lf (ficha do fabricante manda).

## FRP (painel de fibra)

```
área = altura do FRP (do detalhe) × comprimento das paredes que levam FRP − vãos
painéis = arredonda_para_cima(área × (1 + 10%) ÷ área do painel)   (4×8 = 32 sf · 4×10 = 40 sf)
perfil de emenda (division bar, lf) = altura × (número de painéis − 1 por parede)
cantos internos e externos (lf) = altura × número de cantos
perfil de topo (cap, lf) = comprimento das paredes
```
- ⚠️ Cola de FRP: cerca de 1 galão para 2 a 3 painéis 4×8 (ficha do fabricante manda).

## Conversões que dão erro

- 1 sy = 9 sf. 1 m = 3,2808 ft. 1 m² = 10,7639 sf.
- 1/8" = 1'-0" → 1 polegada no papel = 8 ft. 1/4" = 1'-0" → 1 polegada = 4 ft. 3/16" = 1'-0" → 1 polegada = 5,333 ft.
- 72 pontos de PDF = 1 polegada no papel em tamanho real.
- Polegada e fração sempre por `medidas.py pes`, nunca de cabeça.
