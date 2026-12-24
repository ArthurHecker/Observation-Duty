"""Simulação de bancada dos números do design (não é o jogo): a Mancha, os Lavadores e um jogador de mentira.
python3 sim_balanco.py [n]   -> % de vitória por noite e por tipo de jogador
"""
import random, sys, json

VIZ = {
    "porao": ["vo"], "vo": ["porao", "corredor"], "corredor": ["vo", "davi", "sala"], "davi": ["corredor"],
    "cozinha": ["sala"], "sala": ["corredor", "cozinha", "frente"], "frente": ["sala", "guarita"], "guarita": [],
}
CAMS = {1: ["frente", "sala", "cozinha", "corredor", "vo"], 2: ["frente", "sala", "cozinha", "corredor", "vo", "davi"],
        3: ["frente", "sala", "cozinha", "corredor", "vo", "davi", "porao"]}
# segundos de caminhada da van até o cômodo (N1); entre cômodos = diferença pelo corredor
DIST = {"frente": 3, "sala": 6, "cozinha": 8, "corredor": 9, "davi": 11, "vo": 11, "porao": 14}

N = {
    1: dict(hora=90, inter=(55, 75), sev=(.10, .50, .40), vaza=0.55, passo=1.0, trab=(8, 12), alvo=.85),
    2: dict(hora=105, inter=(38, 55), sev=(.15, .45, .40), vaza=0.55, passo=1.15, trab=(8, 12), alvo=.55),
    3: dict(hora=120, inter=(30, 44), sev=(.25, .45, .30), vaza=0.50, passo=1.35, trab=(9, 13), alvo=.30),
}
P = dict(soma=(0.5, 0.9, 1.3), pres=1.5, limiar=50, cai=0.2, leva=0.6, acerto_guarita=5.0, chance_pres=.22)
# jogador: tempo por câmera, chance de perceber por olhada (sutil, média, óbvia), erro de tipo, tempo para reportar, distração
JOG = {
    "passivo": None,
    "novato": dict(olhar=(4.5, 7.5), ve=(.12, .40, .80), erra=.14, rep=4.5, falso=.020),
    "medio": dict(olhar=(3.5, 6.0), ve=(.22, .58, .92), erra=.08, rep=3.5, falso=.010),
    "bom": dict(olhar=(2.6, 4.2), ve=(.42, .80, .98), erra=.04, rep=2.6, falso=.004),
}


def noite(n, jog, seed, nn=None, pp=None):
    r = random.Random(seed); c = (nn or N)[n]; p = pp or P
    dur = c["hora"] * 6; m = {k: 0.0 for k in VIZ}; ativas = []; fila = []; dt = 0.25; t = 0.0
    prox = r.uniform(12, 20); cams = CAMS[n]; cam = 0; J = JOG[jog]
    troca = 0.0; ocupado = 0.0; lav = None; pos = "van"; bloq = 0.0; erros = []; pico = 0; total = resolvidas = 0
    def anda(a, b):
        if a == "van": return DIST[b] * c["passo"]
        if b == "van": return DIST[a] * c["passo"]
        return max(3, abs(DIST[a] - DIST[b]) + 3) * c["passo"]
    while t < dur:
        t += dt
        if t >= prox:
            olhando = cams[cam]
            op = [x for x in cams if x != olhando and sum(1 for a in ativas if a["c"] == x) < 2] or [x for x in cams if x != olhando]
            s = r.choices((0, 1, 2), c["sev"])[0]
            ativas.append(dict(c=r.choice(op), s=s, pres=r.random() < p["chance_pres"], vista=False, ped=False)); total += 1
            prox = t + r.uniform(*c["inter"])
        soma = {k: 0.0 for k in m}
        for a in ativas:
            soma[a["c"]] += p["soma"][a["s"]] * (p["pres"] if a["pres"] else 1)
        ent = {k: 0.0 for k in m}
        for k in m:
            if m[k] > p["limiar"]:
                for v in VIZ[k]:
                    if v in cams or v == "guarita": ent[v] += c["vaza"]
        for k in m:
            g = soma[k] + ent[k]
            m[k] = min(100, max(0, m[k] + (g if g > 0 else -p["cai"]) * dt))
        pico = max(pico, m["guarita"])
        if m["guarita"] >= 100: return dict(ok=False, t=t, pico=100, total=total, res=resolvidas)
        # lavadores
        if lav is None and fila:
            ch = fila.pop(0); lav = dict(ch=ch, fim=anda(pos, ch["c"]), fase="ida")
        elif lav is None and pos != "van":
            lav = dict(ch=None, fim=anda(pos, "van"), fase="volta")
        if lav:
            if lav["fase"] == "volta" and fila:
                ch = fila.pop(0); lav = dict(ch=ch, fim=anda(pos, ch["c"]), fase="ida")
            lav["fim"] -= dt
            if lav["fim"] <= 0:
                if lav["fase"] == "ida": pos = lav["ch"]["c"]; lav.update(fase="trab", fim=r.uniform(*c["trab"]))
                elif lav["fase"] == "trab":
                    a = lav["ch"].get("a")
                    if a in ativas:
                        ativas.remove(a); resolvidas += 1; m[a["c"]] *= 1 - p["leva"]; m["guarita"] = max(0, m["guarita"] - p["acerto_guarita"])
                    lav = None
                else: pos = "van"; lav = None
        # jogador
        if J is None: continue
        bloq = max(0, bloq - dt)
        if ocupado > 0: ocupado -= dt; continue
        troca -= dt
        if troca <= 0:
            cam = (cam + 1) % len(cams); troca = r.uniform(*J["olhar"])
            fora = lav and lav["fase"] == "trab" and pos == cams[cam]
            if not fora:
                for a in ativas:
                    if a["c"] == cams[cam] and not a["ped"] and r.random() < J["ve"][a["s"]]: a["vista"] = True
        if bloq <= 0 and len(fila) < 3:
            alvo = next((a for a in ativas if a["vista"] and not a["ped"]), None)
            if alvo:
                ocupado = J["rep"]
                if r.random() < J["erra"]:
                    fila.append(dict(c=alvo["c"], a=None)); erros.append(t)
                else: alvo["ped"] = True; fila.append(dict(c=alvo["c"], a=alvo))
            elif r.random() < J["falso"] * dt:
                ocupado = J["rep"]; fila.append(dict(c=cams[cam], a=None)); erros.append(t)
            if len(erros) >= 2 and erros[-1] - erros[-2] < 60: bloq = 30; erros = []
    return dict(ok=True, t=t, pico=pico, total=total, res=resolvidas)


def roda(q=400, nn=None, pp=None):
    out = {}
    for j in JOG:
        for n in (1, 2, 3):
            R = [noite(n, j, s, nn, pp) for s in range(q)]
            d = [x["t"] for x in R if not x["ok"]]; h = (nn or N)[n]["hora"]
            out[j, n] = (100 * sum(x["ok"] for x in R) / q, sum(x["pico"] for x in R) / q, sum(x["total"] for x in R) / q,
                         100 * sum(x["res"] for x in R) / max(1, sum(x["total"] for x in R)), (sorted(d)[len(d) // 2] / h) if d else None)
    return out


if __name__ == "__main__":
    q = int(sys.argv[1]) if len(sys.argv) > 1 else 300
    for (j, n), (v, pico, tot, res, hora) in roda(q).items():
        print(f"{j:8s} N{n}  vence {v:5.1f}%  pico médio {pico:5.1f}  anomalias {tot:4.1f}  resolvidas {res:4.0f}%  perde por volta das {('%02d:%02d' % (int(hora), int(hora % 1 * 60))) if hora else '--'}")
