#!/usr/bin/env python3
"""A silhueta que o jogo monta (quadro de origem + pedaço colado) contra a do render, em cada quadro de cada aparição.
É ela que diz quem se mexe quando encarado: onde falta, só um pedaço da pessoa sai do lugar. Onde são vários, confere também a de todos: sem ela, na térmica
só um está gelado, e os Lavadores passam por cima dos outros.
    python3 tools/confere_recortes.py [comodo …]     (precisa de build/placas; sai com 1 se houver diferença)"""
import io, json, os, struct, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
SO_UM = {"cor_atras_dele"}                                                               # o mesmo de tools/blender/recorte.py
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PL = os.path.join(RAIZ, "build", "placas"); VG = os.path.join(RAIZ, "project", "assets", "placas")


def confere(nome):
    b = open(os.path.join(VG, nome + ".vg"), "rb").read(); n = struct.unpack("<I", b[4:8])[0]; imgs = json.loads(b[8:8 + n])["imgs"]; ini = 8 + n; memo, out = {}, []

    def alfa(i, de):                                                                   # a silhueta guardada na imagem i (de = 0: quem reage; 1: todos), nos pontos da tela
        if (i, de) not in memo:
            if len(memo) > 30: memo.clear()
            m = imgs[i]; im = Image.open(io.BytesIO(b[ini + m["o"]:ini + m["o"] + m["t"]])); x0, y0, x1, y1 = m["r"]; t = np.zeros((720, 1280), np.uint8); w = im.width // 2 * de
            if im.mode == "RGBA": t[y0:y1, x0:x1] = np.asarray(im.getchannel("A").crop((w, 0, w + im.width // 2, im.height // 2)).resize((x1 - x0, y1 - y0), Image.BILINEAR))
            memo[(i, de)] = t
        return memo[(i, de)]
    for i, m in enumerate(imgs):
        if "g" not in m: continue
        k = os.path.join(PL, nome, f"{m['id']}_n{m['noite']}"); fi = json.load(open(k + ".gente.json")).get(str(m["q"]), {}) if os.path.isfile(k + ".gente.json") else {}
        if fi.get("gente", 0) > 1 and m["al"] != 2 and m["id"] not in SO_UM: out.append("%s noite %d quadro %d: são %d, e só um tem silhueta" % (m["id"], m["noite"], m["q"], fi["gente"]))
        for de, p in enumerate((k + f"_{m['q']}.gente.png", k + f"_{m['q']}.todos.png")):
            if not os.path.isfile(p) or m["al"] <= de: continue
            x, y = [int(v) for v in np.load(k + "_0.npz")["rect"][:2]]; g = np.asarray(Image.open(p).convert("L")); dele = k + f"_{m['q']}.gente.png"; g = np.maximum(g, np.asarray(Image.open(dele).convert("L"))) if de and os.path.isfile(dele) else g; g = g[:720 - y, :1280 - x]; v = np.zeros((720, 1280), bool); v[y:y + g.shape[0], x:x + g.shape[1]] = g > 127; s = alfa(i, de)
            if "pai" in m: x0, y0, x1, y1 = m["r"]; f = alfa(m["pai"], de).copy(); f[y0:y1, x0:x1] = s[y0:y1, x0:x1]; s = f
            s = s > 127; t = max(1, int(v.sum())); falta, sobra = (v & ~s).sum() / t, (s & ~v).sum() / t
            if (falta > 0.06 or sobra > 0.10) and (falta + sobra) * t > 60: out.append("%s noite %d quadro %d%s: falta %.0f%%, sobra %.0f%% de %d pontos" % (m["id"], m["noite"], m["q"], ", todos" if de else "", falta * 100, sobra * 100, t))
    return nome, out


if __name__ == "__main__":
    ruim = 0
    with ProcessPoolExecutor(2) as ex:
        for c, o in ex.map(confere, sys.argv[1:] or [c for c in sorted(os.listdir(PL)) if os.path.isfile(os.path.join(VG, c + ".vg"))]):
            print(c, "certo" if not o else "%d quadro(s) com a silhueta incompleta" % len(o)); [print("   ", l) for l in o]; ruim += len(o)
    sys.exit(1 if ruim else 0)
