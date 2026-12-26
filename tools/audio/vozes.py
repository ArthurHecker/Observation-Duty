"""Vozes do jogo: gera a fala crua em cada sintetizador (tools/audio/voz_motor.py) e trata (rádio, interfone, secretária).
Quem quiser gravar por cima: um WAV por fala em docs/vozes_gravadas/<id>.wav vale no lugar do sintetizador."""
import csv, hashlib, json, subprocess
from pathlib import Path
from som import *

RAIZ = Path(__file__).resolve().parents[2]; CRU = RAIZ / "build/vozes/cru"
TX = {r["keys"]: r["pt_BR"] for r in csv.DictReader(open(RAIZ / "project/localization/translations.csv"))}
FORA = {"FALA_ELA_FIM", "FALA_BANDIDO", "FALA_CELIA_1", "FALA_CELIA_2"}
# leitura em voz alta diferente da legenda (só pontuação e ritmo)
LE = {"FALA_MANHA_5": "Seis câmeras na casa, e uma nas tuas costas. ... Decora tudo como tá agora. De noite, o que mudar, não foi a gente.", "FALA_MANHA_9": "Banheiro. ... O chão tava molhado quando a gente chegou. E a água dessa casa tá cortada faz um mês.",
      "FALA_PRO_8": "Teu serviço é olhar. Mudou alguma coisa, você aponta onde foi, e os meninos resolvem. ... Você é o olho. Eles são as mãos.", "FALA_TUT_3": "Tem coisa errada aí, Treze. ... Me aponta onde é.",
      "FALA_ADEMAR_ENCARA": "Treze, presta atenção. ... Fantasma, corpo, gente parada: achou, aponta, e sai dessa câmera. Não fica olhando. ... Eles percebem.", "FALA_ADEMAR_ENCARA_2": "Tira o olho daí, Treze! ... Agora!",
      "FALA_PRO_1": "Voltou, Treze? ... Senta. A cadeira range, mas aguenta.", "FALA_MANHA_1": "Treze? ... Ademar, no rádio. Vê se tá chegando imagem aí na guarita.", "FALA_MANHA_7": "Quem ficou aí no quarto? ... Os meninos já tão todos na van. ... Deixa. Deve ser o cabideiro.", "FALA_MANHA_3": "O serviço é casa com queixa estranha. De dia, a equipe caça e limpa. De noite, um agente vigia. ... Nove em cada dez, é cano, gato ou ladrão.", "FALA_PRO_6": "Menos ela, claro.", "FALA_PRO_7": "Viu? Igualzinho.", "FALA_TUT_1": "Ó, tão aí. Nem olha muito pra eles.", "FALA_ADEMAR_NORMAL": "Isso é normal. ... Normal.", "FALA_ADEMAR_ORDEM": "Treze, liga isso! É uma ordem, Treze!", "FALA_ADEMAR_OLHA": "Treze, escuta. ... Quando o sol nascer, você vai ter vontade de olhar. ... Olha. ... É só isso que a gente pede.", "FALA_ADEMAR_PORTA": "Treze. ... Não olha pra trás. ... Limpa essa casa.",
      "FALA_CELIA_1": "Boa noite, aqui é a Célia, a filha. Só queria saber se, se tá tudo bem. ... O Davi não quis dormir hoje. Ele perguntou se o moço da guarita tá com frio. ... Eu não falei pra ele de guarita nenhuma.", "FALA_CELIA_2": "Moço, desculpa ligar de madrugada. O Davi não para de desenhar você. ... Você de costas, numa cadeira. ... E alguém atrás.",
      "RADIO_DOZE": "desliga. ... desliga tudo antes do sol. ... ela não pode me ver.", "RADIO_DOZE_2": "a porta. ... tá aberta por dentro.", "RADIO_NOMES": "Rosa. ... Albertina. ... Olavo. ... Jair.", "RADIO_TREZE": "treze. ... treze. ... treze.",
      "RADIO_REZA": "Ave Maria, cheia de graça, o Senhor é convosco, bendita sois vós entre as mulheres, bendito é o fruto do vosso ventre. Santa Maria, mãe de Deus, rogai por nós, pecadores, agora e na hora da nossa morte.", "RADIO_REZA_2": "Com dois te botaram, com três eu te tiro. O que vigia de noite, de noite seja vigiado. Fecha a porta, fecha a janela, fecha o olho de quem vê.",
      "V_nelson_2_NAO": "Moço. ... Moço, ela tá descendo.", "V_davi_voz": "Tio, deixa eu entrar? Tá frio.",
      "REZA_NELSON": "Pai nosso, que estais no céu, santificado seja o vosso nome, venha a nós o vosso reino, seja feita a vossa vontade, assim na terra como no céu. ... O pão nosso de cada dia nos dai hoje, perdoai as nossas ofensas, assim como nós perdoamos a quem nos tem ofendido, não nos deixeis cair em tentação, mas livrai-nos do mal. ... Livrai-nos do mal. ... Livrai-nos do mal."}
SEM_VOZ = {"V_cracha_azul_CRACHA", "V_cracha_azul_ABRIU", "V_davi_voz_ABRIU", "V_davi_voz_NAO", "V_moca_ABRIU", "V_celia_porta_ABRIU", "V_onze_CRACHA"}


# ── tratamentos ───────────────────────────────────────────────────
def apara(x, lim=0.012, a=0.04, b=0.12):
    e = np.abs(x); k = n(0.02); e = np.convolve(e, np.ones(k) / k, "same"); q = np.nonzero(e > lim * max(e.max() / 0.25, 0.2))[0]
    return x if len(q) == 0 else x[max(0, q[0] - n(a)): q[-1] + n(b)]


def nivela(x, alvo=-18.0):
    """Compressor simples: segura os gritos, sobe os sussurros e acerta o volume médio."""
    k = n(0.05); e = np.sqrt(np.convolve(x ** 2, np.ones(k) / k, "same") + 1e-9); g = (np.maximum(e, 0.02) / 0.1) ** -0.4; y = x * np.convolve(g, np.ones(k) / k, "same"); v = np.abs(y) > 0.02 * np.abs(y).max(); r = np.sqrt((y[v] ** 2).mean()); y = y * (10 ** (alvo / 20) / r); p = np.abs(y).max(); return y if p <= 0.88 else np.tanh(y / 0.88 * 1.05) * 0.88 / np.tanh(max(1.05, p / 0.88 * 1.05))


def sussurra(x, mix=0.7, sem=1):
    """Tira a corda vocal e deixa o sopro: a mesma boca, sem voz."""
    N, h = 1024, 256; j = np.hanning(N); r = dado(sem); x = np.pad(x, N); y = np.zeros(len(x) + N); s = np.zeros_like(y); K = np.hanning(31); K /= K.sum()
    for i in range(0, len(x) - N, h): m = np.abs(np.fft.rfft(x[i:i + N] * j)); m = np.sqrt(np.convolve(m ** 2, K, "same")); f = m * np.exp(1j * r.uniform(0, PI2, len(m))) * np.interp(np.arange(len(m)), [0, 20, 60, 512], [0.05, 0.35, 1.0, 1.7]); y[i:i + N] += np.fft.irfft(f, N) * j; s[i:i + N] += j ** 2
    y = (y / np.maximum(s, 0.3))[: len(x)]; y *= np.sqrt((x ** 2).mean() / max(1e-12, (y ** 2).mean())); return (y * mix + x * (1 - mix))[N:-N]


def radio(x, chia=0.03, forca=5.0, sem=1):
    a = 0.22; x = np.concatenate([zero(a), norma(x), zero(0.26)]); y = satura(banda(x, 380, 2800, 4), forca) * 0.62; r = dado(sem); f = banda(r.normal(0, 1, len(y)), 500, 3400) * chia * 3; y = y + f * (0.8 + 0.4 * np.abs(banda(r.normal(0, 1, len(y)), 0, 3) * 40).clip(0, 1))
    for t in (0.0, len(y) / SR - 0.09): poe(y, banda(ruido(0.085, sem + int(t * 9)), 500, 3400) * ad(0.085, 0.001, 0.03), t, 0.5); poe(y, modos(0.03, [900, 2100], [0.004, 0.003]), t, 0.35)
    return y


def fantasma(x, chia=0.16, sem=3):
    """Rádio que quase não pega: a voz some e volta dentro do chiado."""
    r = dado(sem); x = np.concatenate([zero(0.5), norma(x), zero(0.7)]); m = len(x); v = np.clip(0.62 + banda(r.normal(0, 1, m), 0, 1.6) * 38, 0.18, 1.0); y = satura(banda(x * v, 420, 2400, 4), 4.0) * 0.6 + banda(r.normal(0, 1, m), 300, 3600) * chia * 1.6 * (1.25 - 0.6 * v); f = np.interp(tempo(m / SR)[:m], np.linspace(0, m / SR, 9), r.uniform(900, 2300, 9)); return env(y + np.sin(PI2 * np.cumsum(f) / SR) * 0.012, [(0, 0), (0.12, 1), (m / SR - 0.3, 1), (m / SR, 0)])


def interfone(x, sem=2, chia=0.02): x = np.concatenate([zero(0.10), norma(x), zero(0.25)]); y = satura(banda(x, 420, 3100, 4), 3.4) * 0.6; y = y + 0.22 * corpo(y, [610, 980, 1650], [0.012, 0.010, 0.006], [1, 0.8, 0.5], 0.05)[: len(y)] * 0.06; m = len(y); return y + banda(dado(sem).normal(0, 1, m), 350, 3000) * chia * 2 + (np.sin(PI2 * 120 * np.arange(m) / SR) + 0.6 * np.sin(PI2 * 360 * np.arange(m) / SR)) * 0.010


def secretaria(x, sem=4): x = np.concatenate([zero(0.35), norma(x), zero(0.45)]); t = np.arange(len(x), dtype=float); o = t + 13 * np.sin(PI2 * 0.7 * t / SR) + 4 * np.sin(PI2 * 6.1 * t / SR); y = np.interp(o, t, x); return banda(satura(y, 1.6), 300, 3300, 4) * 0.7 + banda(dado(sem).normal(0, 1, len(x)), 1200, 6000) * 0.012
def reza_perto(x):
    """Seu Nelson segurando a porta, a dois passos de você: meia voz, de costas, sem parar."""
    x = banda(sussurra(tom(x, 0.94), 0.50, 21), 110, 2600, 2); return np.concatenate([zero(0.5), sala(x, 0.45, 0.30, 110, 2400), zero(0.9)])


def abafado(x): return sala(banda(norma(x), 90, 1500, 2), 0.5, 0.35, 90, 1500)
def sem_folego(x):
    """O homem do crachá azul não respira: toda pausa vira o mesmo silêncio curto."""
    k = n(0.02); e = np.convolve(np.abs(x), np.ones(k) / k, "same") > 0.010; sai = []; i = 0; mx = n(0.09)
    while i < len(x):
        j = i
        while j < len(x) and e[j] == e[i]: j += 1
        sai.append(x[i:j] if e[i] else x[i: min(j, i + mx)]); i = j
    return np.concatenate(sai)


def pedidos():
    """id do som → (motor, dados da fala, tratamento)."""
    P = {}; ad_ = lambda x: radio(tom(x, 0.93), 0.022)
    for k in TX:
        if not k.startswith("FALA_") or k in FORA: continue
        grito = k in ("FALA_ADEMAR_ORDEM", "FALA_ADEMAR_ENCARA_2"); grave = k in ("FALA_ADEMAR_OLHA", "FALA_ADEMAR_PORTA", "FALA_PRO_6")
        P["v_" + k[5:].lower()] = ("piper", {"voz": "faber", "veloc": 1.08 if grito else (0.86 if grave else 0.98), "ruido": 0.85 if grito else 0.70}, (lambda x: radio(tom(satura(norma(x), 2.5), 0.985), 0.045, 9.0)) if grito else ad_, k)
    for i in (1, 2): P[f"v_celia_{i}"] = ("kokoro", {"voz": "pf_dora", "veloc": 0.93}, secretaria, f"FALA_CELIA_{i}")
    P["v_bandido"] = ("piper", {"voz": "jeff", "veloc": 1.16, "ruido": 0.9}, lambda x: abafado(satura(norma(x), 2.5)), "FALA_BANDIDO")
    P["v_ela_fim"] = ("kokoro", {"voz": "pf_dora", "veloc": 0.75}, lambda x: sala(sussurra(tom(x, 0.78), 0.35), 2.2, 0.55, 90, 4200), "FALA_ELA_FIM")
    P["v_radio_reza"] = ("kokoro", {"voz": "pf_dora", "veloc": 1.24, "pausa": 0.10}, lambda x: fantasma(sala(sussurra(tom(x, 0.92), 0.55), 0.8, 0.4), 0.10, 11), "RADIO_REZA")
    P["v_radio_reza_2"] = ("kokoro", {"voz": "pf_dora", "veloc": 0.80, "pausa": 0.35}, lambda x: fantasma(sussurra(tom(x, 0.80), 0.45), 0.055, 12), "RADIO_REZA_2")
    P["v_radio_doze"] = ("piper", {"voz": "cadu", "veloc": 0.86, "ruido": 0.8}, lambda x: fantasma(tom(x, 0.97), 0.15, 13), "RADIO_DOZE")
    P["v_radio_doze_2"] = ("piper", {"voz": "cadu", "veloc": 0.80, "ruido": 0.8}, lambda x: fantasma(tom(x, 0.95), 0.17, 14), "RADIO_DOZE_2")
    P["v_radio_nomes"] = ("piper", {"voz": "cadu", "veloc": 0.74, "pausa": 0.7}, lambda x: fantasma(sussurra(tom(x, 0.90), 0.5), 0.12, 15), "RADIO_NOMES")
    P["v_radio_treze"] = ("kokoro", {"voz": "pf_dora", "veloc": 0.72, "pausa": 0.6}, lambda x: fantasma(sussurra(tom(x, 0.78), 0.55), 0.07, 16), "RADIO_TREZE")
    for k in TX:
        if not k.startswith("V_") or k in SEM_VOZ or k[2:].split("_")[0] not in ("nelson", "cracha", "davi", "padeiro", "moca", "celia", "onze"): continue
        q = "v_" + k[2:].lower(); aflito = k.startswith("V_nelson_2")
        if k.startswith("V_nelson"): P[q] = ("kokoro", {"voz": "pm_santa", "veloc": 1.08 if aflito else 0.92}, lambda x: interfone(tom(x, 1.0), 5, 0.022), k)
        elif k.startswith("V_padeiro"): P[q] = ("piper", {"voz": "jeff", "veloc": 0.96, "ruido": 0.75}, lambda x: interfone(tom(x, 0.94), 8, 0.020), k)
        elif k.startswith("V_moca"): P[q] = ("kokoro", {"voz": "pf_dora", "veloc": 0.88}, lambda x: interfone(sussurra(tom(x, 1.08), 0.18, 9), 9, 0.020), k)
        elif k.startswith("V_celia_porta"): P[q] = ("kokoro", {"voz": "pf_dora", "veloc": 0.92}, lambda x: interfone(sem_folego(x), 10, 0.014), k)      # a voz é a mesma da secretária: quem fala é que não é
        elif k.startswith("V_onze"): P[q] = ("kokoro", {"voz": "pf_dora", "veloc": 1.05}, lambda x: interfone(tom(x, 0.90), 11, 0.022), k)
        elif k.startswith("V_cracha"): P[q] = ("kokoro", {"voz": "pm_alex", "veloc": 0.98}, lambda x: interfone(sem_folego(x), 6, 0.012), k)
        else: P[q] = ("kokoro", {"voz": "pf_dora", "veloc": 0.84}, lambda x: interfone(tom(x, 1.22), 7, 0.018), k)
    P["v_reza_nelson"] = ("kokoro", {"voz": "pm_santa", "veloc": 1.16, "pausa": 0.12}, reza_perto, "REZA_NELSON")      # vira laço em gera.py
    P["v_vinheta"] = ("piper", {"voz": "jeff", "veloc": 0.90, "ruido": 0.6}, lambda x: x, "RADIO_VINHETA")
    return P


def metade(x):
    """Fala curta foi dita duas vezes: fica com a segunda (sai mais natural), cortando no silêncio do meio."""
    k = n(0.03); e = np.convolve(np.abs(x), np.ones(k) / k, "same"); a, b = int(len(x) * 0.28), int(len(x) * 0.72); i = a + int(np.argmin(np.convolve(e, np.ones(n(0.12)) / n(0.12), "same")[a:b])); return x[i:]


def sintetiza():
    por = {"piper": {}, "kokoro": {}}; onde = {}
    for q, (motor, d, _, k) in pedidos().items():
        t = (LE[k] if k in LE else TX[k]).replace("…", "..."); t = t.lstrip(". "); dobra = motor == "kokoro" and len(t) < 26; d = dict(d, texto=(t + " ... " + t) if dobra else t); h = hashlib.md5(json.dumps([motor, d], sort_keys=True).encode()).hexdigest()[:10]; arq = CRU / f"{q}_{h}.wav"; por[motor][str(arq)] = d; onde[q] = (arq, dobra)
    for m, ped in por.items():
        if all(Path(a).exists() for a in ped): continue
        f = CRU.parent / f"pedidos_{m}.json"; f.write_text(json.dumps(ped)); subprocess.run(["nice", "-n", "5", str(RAIZ / f"build/vozes/{m}/bin/python"), "tools/audio/voz_motor.py", m, str(f)], cwd=RAIZ, check=True)
    return onde


def todas():
    onde = sintetiza(); sai = {}
    for q, (_, _, trata, k) in pedidos().items():
        g = RAIZ / f"docs/vozes_gravadas/{q[2:]}.wav"; arq, dobra = onde[q]; x = apara(norma(le(g if g.exists() else arq)))
        sai[q] = nivela(trata(apara(metade(x)) if dobra and not g.exists() else x), -18.0 if q != "v_ela_fim" else -20.0)
    return sai


if __name__ == "__main__":
    import sys, time
    t0 = time.time(); (RAIZ / "build/som").mkdir(parents=True, exist_ok=True); tot = 0
    for q, x in todas().items(): x = fim(x); grava(RAIZ / f"build/som/{q}.wav", x); tot += len(x) / SR; print(f"{q:24s} {len(x) / SR:5.2f}s pico {np.abs(x).max():.2f} rms {20 * np.log10(np.sqrt((x ** 2).mean())):.1f}")
    print(f"total {tot:.0f}s de fala em {time.time() - t0:.0f}s")
