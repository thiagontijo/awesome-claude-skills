---
name: plant
description: PLANT no chat. Faz a engenharia completa de um bid a partir das plantas em PDF (medidas, tamanhos, materiais, detalhes de obra), com cada número rastreado até a folha de onde veio, conferência dupla das quantidades e saída no formato que o app PLANT e o Lance importam. Use quando o Thiago pedir "PLANT", "mede essa planta", "takeoff", "levantamento de quantidades", "engenharia do bid", "quanto material vai", ou quando o time de bid precisar de quantidades para uma proposta da Gontijo Construction. Também faz o esboço 3D grátis do projeto para o Lance.
---

# PLANT — engenharia do bid a partir da planta

O PLANT é o programa que mede as plantas e monta a engenharia das propostas de bid da Gontijo Construction. Esta skill faz o mesmo trabalho no chat: lê o PDF, tira as medidas, transforma em material, mão de obra e preço, e entrega no formato que o app PLANT (aba Lance → Importar) e o Lance aceitam.

**Um erro de medida vira um lance errado.** Por isso a regra número um vale acima de tudo:

> **Nenhum número sem origem. Nenhuma medida chutada.** Se a planta não mostra, o valor é **sem dado**, a conta que depende dele não sai, e vira uma pergunta (RFI) para o GC.

## Quando usar

- O Thiago manda uma planta (PDF, foto ou link) e pede medição, quantidades, material ou preço.
- O time de bid (skill `bid-team`) precisa das quantidades de um pacote antes de precificar.
- O Thiago decidiu "entrar" num bid, ou pediu o esboço 3D (seção "Esboço 3D").

## O que entra

1. **Plantas em PDF**: todas as folhas que vierem (arquitetura, RCP, detalhes, cortes, acabamentos).
2. **Specs** (Divisão 09 e o que mais tiver): marca, modelo, espessura, bitola.
3. **Escopo do convite**: quais ofícios a Gontijo vai cotar (o "pacote").
4. **Tabela de custos da empresa** (taxa por hora, produtividade e preço de material por ofício), se o Thiago tiver passado. Sem ela, custo e prazo ficam **sem dado**. Não invente produtividade nem preço.

## Passo a passo (siga na ordem)

### 1. Inventário das folhas
Monte uma tabela: folha (A1.0, A3.1…), título, escala impressa, revisão e data. Leia o índice de folhas, se existir, e confira se nenhuma folha está faltando. Folha citada mas ausente vira RFI.

Para ler o PDF use `scripts/extrair_cotas.py` (texto e cotas com posição, por página) e olhe a página renderizada como imagem quando precisar ver o desenho. Para PDF e imagens, a skill `pdf` ajuda.

### 2. Escala: conferir antes de medir qualquer coisa
- A escala impressa (ex.: 1/4" = 1'-0") **só vale se o PDF estiver em tamanho real.** Plantas reduzidas (11×17 de uma folha 24×36) mudam a escala.
- **Confirme com pelo menos duas cotas impressas** em direções diferentes, longe uma da outra. Use `medidas.py calibrar` com a distância em pontos do PDF e a cota real.
- As duas calibrações têm que bater com **até 0,5%** de diferença. Se não baterem, a folha está distorcida: meça só por cotas impressas e avise.
- Registre a escala de cada folha no inventário.

### 3. Leia as tabelas antes das plantas
São elas que dizem **o que** construir. As plantas dizem **quanto**.
- **Tipos de parede / partition types**: camadas de gesso, montante (tamanho, bitola, espaçamento), isolamento, altura (até a laje, ou até 6" acima do forro).
- **Room finish schedule / legenda de acabamentos**: piso, rodapé, parede e forro de cada ambiente.
- **Door e window schedule**: tamanho de cada vão (para descontar e para contar batentes).
- **RCP (planta de forro)**: tipo de forro, altura, áreas de gesso no forro, sancas, mudanças de nível.
- **Cortes e detalhes**: altura real de parede e de forro, sancas, soffits, detalhes de FRP, de azulejo etc.

### 4. Medição: cota impressa primeiro
- **Ordem de preferência:** (1) cota impressa, (2) soma de cotas encadeadas, (3) medida escalada na folha calibrada. Marque sempre qual foi: `cota impressa A1.1`, `soma de cotas A1.1`, `escalado A1.1 (1/4")`.
- Converta tudo para pés decimais com `medidas.py pes "12'-6 1/2\""`. **Não faça conversão de cabeça.**
- Áreas de ambiente irregular: polígono pelas coordenadas (`medidas.py area`).
- Paredes: comprimento de eixo × altura do tipo de parede − vãos do door/window schedule. Conte **cada face** que recebe acabamento (parede interna costuma ter duas).
- Anote cada medida numa linha: ambiente ou trecho, folha, dimensões, origem, resultado.

### 5. Conferência dupla (obrigatória)
Toda quantidade principal é medida **por dois caminhos independentes**:
- Piso e forro: soma ambiente por ambiente **e** área bruta do pavimento menos áreas fora do escopo.
- Paredes: soma trecho por trecho **e** perímetro dos ambientes ÷ 2 para paredes compartilhadas (ou outro caminho que faça sentido).
- Contagens (portas, luminárias, peças): contar duas vezes, por folha e pelo schedule.

Diferença acima de **1%**: meça de novo até achar o erro. Mostre os dois resultados na entrega. Nunca tire a média para esconder a diferença.

### 6. Da medida ao material
Use `references/formulas.md` e as calculadoras de `scripts/medidas.py` (drywall, montante e guia, tinta, forro modular, piso, azulejo, FRP, rodapé, isolamento).
- **A perda vem separada:** quantidade líquida, % de perda e quantidade com perda, como no PLANT.
- **Material se compra em peça inteira:** chapa, caixa, galão, barra de 10' ou 12'. Arredonde **para cima** no tamanho que existe no mercado.
- Consumo de massa, cola, argamassa e rejunte depende do produto: use a **ficha do fabricante** que está na spec. Se usar a regra de mercado do `formulas.md`, marque como `regra de mercado, confirmar na ficha`.

### 7. Mão de obra, custo e preço (as mesmas contas do PLANT)
- Horas = quantidade ÷ produtividade (unidades por pessoa por dia) × horas por dia. Ou preço por unidade da equipe.
- Material: preço por unidade × quantidade com perda, mais **6,5% de imposto sobre material na Flórida** (o PLANT usa esse padrão, editável).
- Custo total = custo direto × (1 + overhead). Preço = custo total ÷ (1 − margem).
- Sem taxa, produtividade, preço ou overhead da tabela da empresa: **sem dado**. Liste o que falta.
- Preço de mercado só entra com **fonte e data**. Sem fonte, não entra.

### 8. Entrega
Monte nesta ordem:
1. **Resumo**: pacote, área total, totais por ofício, o que ficou sem dado.
2. **Inventário das folhas e escalas** (com as duas calibrações).
3. **Tabela de medidas**: cada linha com folha, dimensões, origem e resultado.
4. **Conferência dupla**: os dois caminhos e a diferença em %.
5. **Lista de material**: item, especificação, quantidade líquida, perda, quantidade com perda, peça de compra e quantidade de peças.
6. **Mão de obra e custo** (ou o que falta para sair).
7. **RFIs, premissas e exclusões**, em inglês, prontas para mandar ao GC.
8. **JSON para o PLANT/Lance**: um objeto por item no formato da aba Lance do PLANT (`references/formato-plant.md`). O Thiago importa no PLANT em Lance → Importar, e o time de bid usa no Lance.
9. **Nota de confiança**: o que foi cota impressa, o que foi escalado e o que é sem dado.

Texto para cliente ou GC sai **em inglês**. A conversa com o Thiago é em português.

### 9. Autoconferência final (não pule)
Antes de entregar, refaça e marque cada item de `references/checklist.md`. O que não passar, corrija ou declare na nota de confiança.

## Esboço 3D (grátis primeiro)

Quando o Thiago decidir entrar num bid ou pedir o 3D:
1. Monte um JSON com os ambientes (polígono em pés, altura do forro) e as paredes medidas no passo 4.
2. Rode `scripts/esboco3d.py entrada.json saida.jpg`. Ele desenha um isométrico simples, com cotas e áreas, de graça.
3. Mostre ao Thiago. Se ele quiser, grave no Lance: `esbocos/<id do pacote>` no banco do artifact do Lance, com `{at, imgs: ["data:image/jpeg;base64,..."], note}` (imagem até ~500 KB). O Lance mostra a foto em "Projeto detalhado".
4. Imagem realista (Kie) **só se o Thiago pedir**, com o custo confirmado antes. Confira o prompt várias vezes antes de gastar crédito.

## Nunca

- Chutar uma cota que a planta não mostra.
- Medir numa folha sem escala conferida.
- Esconder diferença da conferência dupla.
- Usar preço de mercado sem fonte e data.
- Arredondar material para baixo.
- Gastar crédito de geração de imagem sem o OK do Thiago.
