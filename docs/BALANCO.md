# Equilíbrio das noites

Medido em 29-12-2026 com robôs que jogam a simulação de verdade do jogo, com todos os eventos do roteiro ligados: **120 noites por combinação**, cada uma com um sorteio diferente. Todo número de equilíbrio está em `project/data/nights.json`.

## Vitórias na primeira tentativa

| | Noite 1 | Noite 2 | Noite 3 |
|---|---|---|---|
| **Meta (jogador médio)** | **88%** | **58%** | **42%** |
| Quem não joga | 1% | 0% | 0% |
| Novato | 65% | 8% | 3% |
| Jogador médio | 94% | 63% | 45% |
| Jogador bom | 99% | 94% | 88% |

O jogador médio fica a até 10 pontos da meta nas três noites. **Quem não joga ainda vence** na Noite 1.

## Como é uma noite

| Noite | Jogador | Anomalias | Resolve | Erros | Noites em que ela chega ao vidro | Perde por encarar | Hora em que perde (mediana) |
|---|---|---|---|---|---|---|---|
| 1 | Quem não joga | 7,8 | 0% | 0,0 | 98% | 2% | 03:16 |
| 1 | Novato | 32,7 | 84% | 20,1 | 50% | 0% | 04:54 |
| 1 | Jogador médio | 36,2 | 93% | 12,8 | 17% | 0% | 04:20 |
| 1 | Jogador bom | 37,3 | 97% | 5,9 | 4% | 0% | 05:00 |
| 2 | Quem não joga | 6,3 | 0% | 0,0 | 89% | 12% | 01:21 |
| 2 | Novato | 21,3 | 66% | 12,8 | 98% | 0% | 01:57 |
| 2 | Jogador médio | 45,7 | 89% | 13,5 | 67% | 0% | 02:23 |
| 2 | Jogador bom | 56,7 | 97% | 7,0 | 20% | 0% | 04:22 |
| 3 | Quem não joga | 7,3 | 0% | 0,0 | 90% | 15% | 01:19 |
| 3 | Novato | 22,9 | 64% | 10,8 | 100% | 0% | 01:39 |
| 3 | Jogador médio | 52,2 | 85% | 12,2 | 88% | 0% | 02:45 |
| 3 | Jogador bom | 72,0 | 93% | 7,0 | 34% | 0% | 02:17 |

## Notas de quem vence

Em 120 noites por combinação. A nota é a parte resolvida; cada chamado à toa tira meia aparição, cada passo que ela deu além do primeiro tira 4 pontos, e cada evidência nova dá 3 (que aqui não entra na conta).

| Noite | Jogador | S | A | B | C | D |
|---|---|---|---|---|---|---|
| 1 | Novato | 0 | 0 | 0 | 34 | 44 |
| 1 | Jogador médio | 0 | 0 | 40 | 69 | 4 |
| 1 | Jogador bom | 0 | 40 | 77 | 2 | 0 |
| 2 | Novato | 0 | 0 | 0 | 6 | 4 |
| 2 | Jogador médio | 0 | 0 | 16 | 58 | 2 |
| 2 | Jogador bom | 0 | 12 | 96 | 5 | 0 |
| 3 | Novato | 0 | 0 | 0 | 3 | 1 |
| 3 | Jogador médio | 0 | 0 | 5 | 48 | 1 |
| 3 | Jogador bom | 0 | 2 | 92 | 11 | 0 |

## Os números de cada noite

| | Noite 1 | Noite 2 | Noite 3 |
|---|---|---|---|
| Duração | 30,0 min | 30,0 min | 30,0 min |
| Intervalo entre anomalias, antes das 3 | 92 a 124 s | 75 a 99 s | 75 a 101 s |
| Intervalo depois das 3 | 48 a 66 s | 39 a 54 s | 35 a 49 s |
| Leves / médias / fortes, à meia-noite | 100% / 0% / 0% | 65% / 25% / 10% | 58% / 26% / 16% |
| Leves / médias / fortes, no fim da noite | 35% / 28% / 37% | 42% / 26% / 32% | 40% / 25% / 35% |
| Sutil / média / óbvia | 35% / 40% / 25% | 50% / 33% / 17% | 50% / 33% / 17% |
| Anomalias para cada passo dela | desde 00:00: 1, 2, 3, 4, 5; desde 03:00: 2, 3, 4, 5, 6; desde 05:00: 2, 3, 4, 6, 7 | desde 00:00: 1, 2, 3, 4, 5; desde 03:00: 2, 3, 4, 6, 7; desde 05:00: 2, 3, 5, 7, 9 | desde 00:00: 2, 3, 4, 5, 6; desde 03:00: 2, 3, 5, 7, 8; desde 05:00: 3, 4, 6, 9, 11 |
| Tempo com ela no vidro | 30 s | 30 s | 38 s |
| Anomalias ao mesmo tempo, no máximo | desde 00:00: 4; desde 03:00: 6; desde 05:00: 8 | desde 00:00: 7; desde 03:00: 9; desde 05:00: 12 | desde 00:00: 8; desde 03:00: 12; desde 05:00: 15 |
| Olhar seguido: ela se mexe, chega perto, encosta na lente, mata | 11 s / 19 s / 27 s / 35 s | 9 s / 16 s / 23 s / 30 s | 8 s / 14 s / 20 s / 26 s |
| Coisas que mudam na casa quando entra a visita errada | 3 | 4 | 5 |

Para os passos dela, um objeto fora do lugar conta metade do que conta uma aparição: a casa tem muitas mudanças pequenas, e elas são as mais difíceis de achar. Os chamados à toa são esquecidos aos poucos, um de cada vez, se você parar de errar.

## Os robôs

Eles olham uma câmera por vez, percebem uma mudança com uma certa chance por olhada (sutil, média, óbvia), demoram para mandar e às vezes apontam o lugar errado. Quando alguém percebe o olhar deles, trocam de câmera. De tempos em tempos olham pela janela, para saber se ainda falta resolver alguma coisa, e atendem o interfone. Cada regra do Manual eles cumprem com uma chance: 45% o novato, 75% o médio, 95% o bom.

| Jogador | Olha cada câmera por | Percebe (sutil / média / óbvia) | Aponta o lugar errado |
|---|---|---|---|
| Novato | 4,5 a 7,5 s | 12 / 40 / 80% | 14% |
| Jogador médio | 3,5 a 6 s | 22 / 58 / 92% | 8% |
| Jogador bom | 2,6 a 4,2 s | 42 / 80 / 98% | 4% |

**O que isto não mede:** se é divertido, se assusta e se uma pessoa de verdade percebe as mudanças numa tela de celular. Os robôs percebem por sorteio, e não por memória: decorar a casa pode ser mais difícil ou mais fácil do que a conta supõe. Isso só jogando.

## Medir de novo

```bash
tools/balance.sh 200 passivo,novato,medio,bom > build/balanco.txt
python3 tools/balanco_md.py build/balanco.txt
```

Mudou alguma coisa em `nights.json`? Rode antes com 40 noites (`tools/balance.sh 40 medio`) para acertar o rumo.
