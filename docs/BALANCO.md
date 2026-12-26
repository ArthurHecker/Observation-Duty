# Equilíbrio das noites

Medido em 26-12-2026 com robôs que jogam a simulação de verdade do jogo, com todos os eventos do roteiro ligados: **200 noites por combinação**, cada uma com um sorteio diferente. Todo número de equilíbrio está em `project/data/nights.json`.

## Vitórias na primeira tentativa

| | Noite 1 | Noite 2 | Noite 3 |
|---|---|---|---|
| **Meta (jogador médio)** | **88%** | **58%** | **42%** |
| Quem não joga | 0% | 0% | 0% |
| Novato | 66% | 4% | 5% |
| Jogador médio | 94% | 58% | 42% |
| Jogador bom | 100% | 93% | 82% |

O jogador médio fica a até 10 pontos da meta nas três noites. Quem não joga perde sempre.

## Como é uma noite

| Noite | Jogador | Anomalias | Resolve | Erros | Noites em que ela chega ao vidro | Perde por encarar | Hora em que perde (mediana) |
|---|---|---|---|---|---|---|---|
| 1 | Quem não joga | 7,2 | 0% | 0,0 | 100% | 0% | 03:06 |
| 1 | Novato | 31,7 | 88% | 19,7 | 60% | 0% | 04:45 |
| 1 | Jogador médio | 35,2 | 96% | 13,2 | 21% | 0% | 04:37 |
| 1 | Jogador bom | 36,6 | 99% | 5,7 | 2% | 0% | não perde |
| 2 | Quem não joga | 5,6 | 0% | 0,0 | 92% | 10% | 01:08 |
| 2 | Novato | 21,1 | 74% | 10,6 | 100% | 0% | 02:00 |
| 2 | Jogador médio | 44,1 | 92% | 11,8 | 80% | 0% | 03:36 |
| 2 | Jogador bom | 56,7 | 98% | 6,6 | 32% | 0% | 04:13 |
| 3 | Quem não joga | 6,5 | 0% | 0,0 | 94% | 12% | 01:12 |
| 3 | Novato | 32,3 | 78% | 12,6 | 100% | 0% | 02:34 |
| 3 | Jogador médio | 63,1 | 89% | 12,4 | 96% | 0% | 05:16 |
| 3 | Jogador bom | 78,9 | 95% | 6,5 | 60% | 0% | 05:32 |

## Notas de quem vence

| Noite | Jogador | S | A | B | C | D |
|---|---|---|---|---|---|---|
| 1 | Novato | 0 | 0 | 0 | 1 | 130 |
| 1 | Jogador médio | 0 | 0 | 3 | 111 | 75 |
| 1 | Jogador bom | 0 | 23 | 138 | 39 | 0 |
| 2 | Novato | 0 | 0 | 0 | 0 | 9 |
| 2 | Jogador médio | 0 | 0 | 0 | 46 | 69 |
| 2 | Jogador bom | 0 | 3 | 91 | 91 | 1 |
| 3 | Novato | 0 | 0 | 0 | 0 | 10 |
| 3 | Jogador médio | 0 | 0 | 0 | 19 | 66 |
| 3 | Jogador bom | 0 | 0 | 49 | 112 | 3 |

## Os números de cada noite

| | Noite 1 | Noite 2 | Noite 3 |
|---|---|---|---|
| Duração | 30,0 min | 30,0 min | 30,0 min |
| Intervalo entre anomalias, antes das 3 | 92 a 124 s | 70 a 92 s | 70 a 94 s |
| Intervalo depois das 3 | 48 a 66 s | 36 a 50 s | 32 a 45 s |
| Leves / médias / fortes, à meia-noite | 100% / 0% / 0% | 45% / 40% / 15% | 30% / 40% / 30% |
| Leves / médias / fortes, no fim da noite | 10% / 30% / 60% | 15% / 35% / 50% | 10% / 30% / 60% |
| Sutil / média / óbvia | 10% / 50% / 40% | 30% / 45% / 25% | 20% / 45% / 35% |
| Anomalias para cada passo dela | desde 00:00: 1, 2, 3, 4, 5; desde 03:00: 2, 3, 4, 5, 6; desde 05:00: 2, 3, 4, 6, 7 | desde 00:00: 1, 2, 3, 4, 5; desde 03:00: 2, 3, 4, 5, 6; desde 05:00: 2, 3, 5, 6, 8 | desde 00:00: 2, 3, 4, 5, 6; desde 03:00: 2, 4, 5, 7, 8; desde 05:00: 3, 4, 6, 8, 10 |
| Tempo com ela no vidro | 30 s | 26 s | 40 s |
| Anomalias ao mesmo tempo, no máximo | desde 00:00: 4; desde 03:00: 6; desde 05:00: 8 | desde 00:00: 7; desde 03:00: 9; desde 05:00: 12 | desde 00:00: 8; desde 03:00: 12; desde 05:00: 15 |
| Olhar seguido: ela se mexe, chega perto, encosta na lente, mata | 11 s / 19 s / 27 s / 35 s | 9 s / 16 s / 23 s / 30 s | 8 s / 14 s / 20 s / 26 s |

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
