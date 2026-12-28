#!/usr/bin/env python3
"""As falas do jogo repartidas por personagem, para a página de gravação (deploy/web/estudio).
  python3 tools/audio/roteiro.py <pasta do estúdio> [pasta dos sons, vista de lá]"""
import json, sys
from pathlib import Path
import vozes as V

GENTE = [("ademar", "Seu Ademar", "Seu chefe, no rádio. Uns 60 anos.", "Voz grossa e cansada, de quem fala baixo no rádio e já viu isso antes. Sem pressa."),
    ("nelson", "Seu Nelson", "O vizinho, 71 anos.", "Gentil e preocupado. Fala perto do interfone, meio sem jeito de incomodar."),
    ("padeiro", "Tião", "O padeiro, 55 anos.", "Bem-humorado, com sono. Conversa de quem traz pão às quatro da manhã."),
    ("onze", "A Onze", "Ela vigiou este posto antes de você. Uns 60 anos.", "Baixo e depressa, olhando para trás. Está com medo de verdade."),
    ("coveiro", "Anselmo", "O coveiro, 64 anos.", "Voz funda, frases curtas. Conta coisas horríveis como quem fala do tempo."),
    ("medico", "Doutor Amadeu", "O médico da família, 76 anos.", "Educado, envergonhado. Cada resposta custa a sair."),
    ("eletricista", "Valdir", "Da companhia de luz, 42 anos.", "Prático, direto, meio rouco. Já não se espanta com esta rua."),
    ("padre", "Padre Olímpio", "O antigo pároco, 82 anos.", "Lento, com o ar curto. Fala como quem confessa."),
    ("motorista", "Lourival", "Dirige a van dos Lavadores, 50 anos.", "Nervoso e simpático. Fala demais porque na van ninguém fala."),
    ("carteiro", "Geraldo", "O carteiro, 58 anos.", "Tranquilo, quase alegre. O assunto é que é estranho."),
    ("celia", "Célia", "A filha, na secretária eletrônica. 39 anos.", "Recado de telefone, tarde da noite, tentando parecer calma."),
    ("locutor", "O locutor", "A vinheta da rádio.", "Locutor de rádio do interior, em 1998."),
    ("ladrao", "O ladrão", "Alguém dentro da casa.", "Sussurro bravo, atrás de uma parede."),
    ("ela", "Ela", "Dona Albertina.", "Bem baixo e devagar, como quem chama um neto. Sem voz de monstro: o carinho é que assusta."),
    ("jair", "Jair, o Doze", "O vigia de antes. Já não é gente.", "Sem emoção nenhuma e sem parar para respirar."),
    ("cracha", "O homem do crachá azul", "Diz que é da empresa.", "Simpático demais, sempre no mesmo tom. Não respira entre as frases."),
    ("moca", "A moça", "Diz que o carro quebrou.", "Doce e parada. Nunca pisca, e dá para ouvir isso."),
    ("celia_porta", "Quem parece a Célia", "A voz é a mesma do recado.", "A mesma pessoa que gravou a Célia, só que contente demais."),
    ("davi", "A voz de menino", "Pede para entrar.", "Voz de criança, sem choro. Um adulto também pode gravar: o jogo afina."),
    ("voce", "Você", "Alguém com a sua voz.", "Fale normal, como você mesmo. É para parecer você."),
    ("olavo", "Olavo", "O marceneiro. Morreu em 1975.", "Seco e educado, muito devagar. O jogo engrossa a voz depois."),
    ("cantores", "As crianças", "Cantores de Natal.", "Animadas e juntas demais. O jogo transforma uma voz em três."),
    ("censo", "O recenseador", "Quer contar as pessoas da casa.", "Voz de gravação: tudo no mesmo tom."),
    ("trouxa", "A mulher da trouxa", "Pede que você segure a criança.", "Cansada e gentil, quase um sussurro."),
    ("rosa", "Rosa", "A primeira benzedeira da casa. Morreu em 1951.", "Firme e arrependida, bem devagar. O jogo põe o chiado."),
    ("joaquim", "Joaquim", "Quem construiu a casa, em 1920.", "Homem do campo, seco, sem emoção."),
    ("menina", "A menina", "Tem seis anos, desde 1927.", "Voz de criança, curiosa, sem medo. Um adulto também pode gravar: o jogo afina."),
    ("luto", "Quem veio ao velório", "Gente da rua, em novembro.", "Baixo, como se fala perto de um caixão."),
    ("auditor", "A auditoria", "Diz que é do Véu.", "Formal e baixo, como se falasse debaixo d'água.")]


def de_quem(k):
    """A chave do texto → a pessoa que fala."""
    if k.startswith("V_"): p = k[2:].split("_"); return "celia_porta" if p[0] == "celia" else p[0]
    if k.startswith("ESC_L_"): return ("rosa", "olavo", "ela", "joaquim")[list(V.LUGARES).index(k[6:]) % 4]
    if k.startswith("ESC_"): p = k[4:].split("_")[0].lower(); return {"avo": "ela", "treze": "ela", "doze": "jair"}.get(p, p)
    if k.startswith("SOPRO") or k in ("RADIO_DOZE", "RADIO_DOZE_2", "RADIO_NOMES"): return "jair"
    if k in ("FALA_ELA_FIM", "RADIO_TREZE", "RADIO_REZA", "RADIO_REZA_2"): return "ela"
    return {"REZA_NELSON": "nelson", "RADIO_VINHETA": "locutor", "FALA_BANDIDO": "ladrao", "FALA_CELIA_1": "celia", "FALA_CELIA_2": "celia"}.get(k, "ademar")


GRITA = {"FALA_ADEMAR_ORDEM", "FALA_ADEMAR_ENCARA_2"}


def monta():
    F = []
    for q, (_, _, _, k) in V.pedidos().items():
        f = {"id": q[2:], "g": de_quem(k), "t": (V.LE.get(k) or V.TX[k]).replace(" ... ", " … ").strip()}
        if k in GRITA: f["d"] = "Gritando no rádio, assustado por você."
        elif k == "REZA_NELSON": f["d"] = "Rezando sem parar, de costas, em meia voz."
        elif k in ("RADIO_REZA", "RADIO_REZA_2"): f["d"] = "Uma reza no meio do chiado. Depressa e sem emoção."
        elif k.startswith("SOPRO"): f["d"] = "Sussurro no ouvido, para avisar você sem ela ouvir."
        F.append(f)
    ids = {g[0] for g in GENTE}; assert not [f for f in F if f["g"] not in ids], [f for f in F if f["g"] not in ids]
    return {"gente": [dict(zip(("id", "nome", "quem", "jeito"), g)) for g in GENTE if any(f["g"] == g[0] for f in F)], "falas": F}


if __name__ == "__main__":
    d = monta(); d["som"] = sys.argv[2] if len(sys.argv) > 2 else ""; Path(sys.argv[1], "falas.json").write_text(json.dumps(d, ensure_ascii=False, separators=(",", ":")), encoding="utf-8"); print(len(d["falas"]), "falas de", len(d["gente"]), "personagens")
