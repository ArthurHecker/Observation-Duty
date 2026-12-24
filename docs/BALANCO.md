# Equilíbrio das noites

Medido em 24-12-2026 com robôs que jogam a simulação de verdade do jogo, com todos os eventos do roteiro ligados: **200 noites por combinação**, cada uma com um sorteio diferente. Todo número de equilíbrio está em `project/data/nights.json`.

## Vitórias na primeira tentativa

| | Noite 1 | Noite 2 | Noite 3 |
|---|---|---|---|
| **Meta (jogador médio)** | **88%** | **58%** | **42%** |
| Quem não joga | 0% | 0% | 0% |
| Novato | 60% | 15% | 6% |
| Jogador médio | 90% | 61% | 40% |
| Jogador bom | 100% | 96% | 81% |

O jogador médio fica a até 10 pontos da meta nas três noites. Quem não joga perde sempre.

## Como é uma noite

| Noite | Jogador | Anomalias | Resolve | Erros | Noites em que ela chega ao vidro | Hora em que perde (mediana) |
|---|---|---|---|---|---|---|
| 1 | Quem não joga | 7,2 | 0% | 0,0 | 100% | 03:10 |
| 1 | Novato | 16,4 | 87% | 13,1 | 67% | 04:54 |
| 1 | Jogador médio | 17,4 | 96% | 8,9 | 28% | 04:47 |
| 1 | Jogador bom | 17,9 | 100% | 4,1 | 9% | 04:57 |
| 2 | Quem não joga | 4,8 | 0% | 0,0 | 100% | 01:24 |
| 2 | Novato | 15,1 | 74% | 7,8 | 99% | 02:39 |
| 2 | Jogador médio | 22,4 | 91% | 7,5 | 80% | 03:38 |
| 2 | Jogador bom | 26,3 | 98% | 4,1 | 37% | 02:57 |
| 3 | Quem não joga | 5,0 | 0% | 0,0 | 100% | 01:22 |
| 3 | Novato | 13,7 | 74% | 6,2 | 100% | 02:09 |
| 3 | Jogador médio | 23,2 | 89% | 6,2 | 98% | 03:04 |
| 3 | Jogador bom | 32,3 | 97% | 4,2 | 78% | 03:49 |

## Notas de quem vence

| Noite | Jogador | S | A | B | C | D |
|---|---|---|---|---|---|---|
| 1 | Novato | 0 | 0 | 0 | 31 | 88 |
| 1 | Jogador médio | 0 | 0 | 38 | 137 | 6 |
| 1 | Jogador bom | 2 | 48 | 127 | 22 | 0 |
| 2 | Novato | 0 | 0 | 0 | 3 | 27 |
| 2 | Jogador médio | 0 | 0 | 7 | 95 | 20 |
| 2 | Jogador bom | 0 | 8 | 140 | 45 | 0 |
| 3 | Novato | 0 | 0 | 0 | 3 | 10 |
| 3 | Jogador médio | 0 | 0 | 1 | 69 | 9 |
| 3 | Jogador bom | 0 | 3 | 95 | 64 | 0 |

## Os números de cada noite

| | Noite 1 | Noite 2 | Noite 3 |
|---|---|---|---|
| Duração | 20,0 min | 20,0 min | 20,0 min |
| Intervalo entre anomalias, antes das 3 | 125 a 160 s | 88 a 114 s | 104 a 134 s |
| Intervalo depois das 3 | 116 a 148 s | 72 a 96 s | 68 a 92 s |
| Leves / médias / fortes, à meia-noite | 100% / 0% / 0% | 45% / 40% / 15% | 30% / 40% / 30% |
| Leves / médias / fortes, no fim da noite | 10% / 30% / 60% | 15% / 35% / 50% | 10% / 30% / 60% |
| Sutil / média / óbvia | 10% / 50% / 40% | 30% / 45% / 25% | 20% / 45% / 35% |
| Anomalias para cada passo dela | 1, 2, 3, 3, 4 | 1, 2, 3, 3, 4 | 1, 2, 3, 3, 4 |
| Tempo com ela no vidro | 30 s | 30 s | 34 s |
| Anomalias ao mesmo tempo, no máximo | 5 | 7 | 8 |

## Os robôs

Eles olham uma câmera por vez, percebem uma mudança com uma certa chance por olhada (sutil, média, óbvia), demoram para mandar e às vezes erram o tipo. De tempos em tempos olham pela janela, para saber se ainda falta resolver alguma coisa, e atendem o interfone. Cada regra do Manual eles cumprem com uma chance: 45% o novato, 75% o médio, 95% o bom.

| Jogador | Olha cada câmera por | Percebe (sutil / média / óbvia) | Erra o tipo |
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
