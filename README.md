# Vigia 13

*Quem vigia, é vigiado.*

Jogo de terror para celular, da Acker Interactive. Você é o vigia noturno de uma empresa de limpeza espiritual: por três noites, olha as câmeras de um casarão velho, percebe o que
mudou e manda uma equipe encapuzada limpar. Cada coisa que passa despercebida traz alguém um passo mais perto da janela da sua guarita.

São três noites de 30 minutos, 11 câmeras infravermelhas e 940 aparições e mudanças, sorteadas a cada partida. Para avisar a equipe, você liga o Reportar e leva a bolinha até o que mudou.

A cada noite o Manual ganha regras que só valem naquele plantão, sorteadas entre 48, e até 22 pessoas diferentes podem tocar o interfone. Algumas não são pessoas: a CAM 0 mostra quem está no portão. Para uma partida mais rápida
há o plantão curto, de 15 minutos. Os vales que cada turno paga viram material no Almoxarifado.

(Observation Duty é só o codinome do repositório.)

## Rodar

Precisa do [Godot 4.7.2](https://godotengine.org) em `engine/godot` (no Linux, `tools/setup_godot.sh` baixa). Os scripts de arte usam Blender 4 e Python 3 com numpy e Pillow, mas o jogo roda sem eles: as imagens e os sons
prontos já estão em `project/assets/`.

| Para | Comando |
|---|---|
| Abrir o jogo | `engine/godot --path project` |
| Rodar os testes | `tools/run_tests.sh` (`tools/run_tests.sh rapido` roda só os que não abrem tela) |
| Exportar para o navegador | `tools/export_web.sh` → `build/web/` |
| Servir a versão web com senha | `python3 tools/serve_web.py` (instruções no começo do arquivo) |
| Gerar o APK de teste ou o AAB | `python tools/build_android.py apk` ou `aab` (veja [docs/PUBLICACAO.md](docs/PUBLICACAO.md)) |

## Onde fica cada coisa

| Pasta | O que tem |
|---|---|
| `project/scripts/core/` | a simulação da noite: anomalias, a aproximação dela, Lavadores, guarita, roteiro. Não depende de tela |
| `project/scripts/ui/` e `view/` | as telas e o desenho das câmeras |
| `project/data/` | tudo o que é número ou lista: noites, eventos, anomalias, evidências |
| `project/localization/` | os textos em português e inglês |
| `project/assets/` | placas das câmeras, retratos, sons, fontes |
| `project/tests/` | testes, robôs de equilíbrio e a ferramenta de prints |
| `tools/` | os geradores: Blender (cômodos), arte, áudio, dados |
| `docs/` | os documentos abaixo, prints e referências |

## Documentos

- [resumo.jpg](docs/prints/resumo.jpg): o jogo em doze telas. As outras estão em [prints/](docs/prints/).
- [HISTORIA.md](docs/HISTORIA.md): a história inteira, do passado da casa aos finais (conta tudo).
- [Aparicoes/](Aparicoes/): uma página com foto para cada coisa que pode acontecer, por cômodo, e como reportar.
- `/estudio/` na versão web: a página para gravar as falas com voz de gente. `tools/audio/poe_vozes.sh` põe as gravações no jogo.
- [BALANCO.md](docs/BALANCO.md): quantas vezes cada tipo de jogador vence cada noite.
- [PUBLICACAO.md](docs/PUBLICACAO.md) e [CREDITOS.md](docs/CREDITOS.md): loja e licenças.
