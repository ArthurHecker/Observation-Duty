#!/usr/bin/env python3
"""As aparições da rodada 7: um arquivo por cômodo em tools/dados/novas/<comodo>.txt, um bloco por aparição. Os geradores (dados, visuais, textos) e as páginas da
pasta Aparicoes leem daqui.
    python3 tools/dados/novas.py [arquivo …]      confere os blocos e conta por força e por noite

    [ban_torneira]
    titulo: A torneira da pia abre sozinha          o que se vê (título da página)
    tipo: movimento                                 só para o motor: ver TIPOS
    grav: M                                         S sutil | M dá para notar | O salta aos olhos
    forca: 1                                        1 leve, tem explicação | 2 estranha | 3 medonha
    noites: 1 2 3
    lugar: pia                                      o que ela ocupa no cômodo: duas com um lugar em comum não saem juntas ("tudo_x" toma o cômodo inteiro)
    olhar: 0                                        1 = percebe quem olha muito tempo (gente, bicho, corpo, coisa viva)
    visual: {"tipo": "sequencia", "dura": 5}        como se mexe; sem a linha, é parada
    laudo: Torneira fechada. O registro da rua está cortado há um mês.
    report: Tap closed. The street valve has been shut for a month.
    historia: 1951 | A Rosa se lavava aqui antes de rezar.      (opcional) de quando é e o que conta da história da casa
    mira: 0.10,0.20,0.30,0.45                       (opcional) onde marcar na página, quando a conta sozinha erra
    quadros: 8                                      (opcional, rodada 8) quantas poses: 8 = de 0 a 1, v7 = de −1 a 1, i3 = 0, 1, 2 (tools/blender/r8.py lê daqui)
Opcionais do motor: passos: 3 (anda a cada visita), vivo: 1 (pode começar com a câmera aberta), agenda: 1 (só vem quando a noite marca), depois: 03:40, ferramenta: mic|ir|term|fant."""
import glob, json, os, re, sys
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "novas")
TIPOS = "movimento sumico aparicao abertura luz imagem aparelho invasor marca sombra presenca fantasma corpo sangue som interferencia buraco".split()
OBRIGA = "titulo tipo grav forca noites lugar laudo report".split(); PODE = "olhar visual historia mira passos vivo agenda depois ferramenta comodos quadros".split()


def le(so=None):
    """[{id, comodo, …}] na ordem dos arquivos. Bloco torto para tudo, com o nome do arquivo e a linha."""
    out = []; vistos = {}
    for arq in sorted(glob.glob(os.path.join(D, "*.txt"))):
        com = os.path.basename(arq)[:-4]; b = None
        if so and com not in so: continue
        for n, l in enumerate(open(arq, encoding="utf-8"), 1):
            l = l.rstrip("\n"); erro = lambda m: sys.exit(f"{os.path.relpath(arq)}:{n}: {m}: {l}")
            if not l.strip() or l.lstrip().startswith("#"): continue
            m = re.match(r"\[([a-z][a-z0-9_]+)\]\s*$", l)
            if m:
                if m[1] in vistos: erro("repetida, já está em " + vistos[m[1]])
                vistos[m[1]] = com; b = {"id": m[1], "comodo": com, "_onde": f"{os.path.relpath(arq)}:{n}"}; out.append(b); continue
            k, s, v = l.partition(":"); k, v = k.strip(), v.strip()
            if b is None or not s or k not in OBRIGA + PODE: erro("linha que não entendi")
            if k in b: erro("campo repetido")
            if not v: erro("campo vazio")
            if k == "visual":
                try: v = json.loads(v)
                except ValueError as x: erro("visual não é JSON (%s)" % x)
            elif k in ("forca", "olhar", "passos", "vivo", "agenda"): v = int(v)
            elif k == "noites": v = [int(x) for x in v.split()]
            elif k in ("lugar", "comodos"): v = v.split()
            b[k] = v
    com = None
    for n, l in enumerate(open(os.path.join(os.path.dirname(D), "sutis.txt"), encoding="utf-8"), 1):                    # rodada 9: as pequenas, uma por linha
        l = l.strip()
        if l.startswith("## "): com = l[3:]
        elif l and l[0] != "#" and not (so and com not in so):
            c = [x.strip() for x in l.split(" | ")]
            if len(c) != 7 or c[0] in vistos: sys.exit(f"sutis.txt:{n}: linha torta ou repetida: {l[:80]}")
            vistos[c[0]] = com; out.append({"id": c[0], "comodo": com, "_onde": f"sutis.txt:{n}", "tipo": c[1], "grav": "S", "forca": 1, "noites": [1, 2, 3], "lugar": c[2].split(), "acao": c[3], "titulo": c[4], "laudo": c[5], "report": c[6]})
    for b in out:
        f = [k for k in OBRIGA if k not in b]
        if f: sys.exit(f"{b['_onde']} [{b['id']}]: falta {', '.join(f)}")
        if b["tipo"] not in TIPOS or b["grav"] not in ("S", "M", "O") or b["forca"] not in (1, 2, 3) or not set(b["noites"]) <= {1, 2, 3}: sys.exit(f"{b['_onde']} [{b['id']}]: tipo, grav, forca ou noites fora do que existe")
        if b["tipo"] == "invasor": sys.exit(f"{b['_onde']} [{b['id']}]: invasor é só quem rouba (core/ladroes.gd); gente parada na cena é presenca")
        if not re.match(r"[^.]+\. .+", b["laudo"]) or not re.match(r"[^.]+\. .+", b["report"]): sys.exit(f"{b['_onde']} [{b['id']}]: o laudo tem duas partes: o que foi feito. O detalhe que não fecha.")
        if any(c in b["laudo"] + b["report"] + b["titulo"] for c in "—|"): sys.exit(f"{b['_onde']} [{b['id']}]: sem travessão nem barra nos textos")
    return out


if __name__ == "__main__":
    L = le([a.replace(".txt", "").split("/")[-1] for a in sys.argv[1:]] or None)
    for c in sorted({b["comodo"] for b in L}):
        q = [b for b in L if b["comodo"] == c]; print(f"{c}: {len(q)} aparições;", " ".join(f"força {f}: {sum(b['forca'] == f for b in q)}" for f in (1, 2, 3)), "|", " ".join(f"noite {n}: {sum(n in b['noites'] for b in q)}" for n in (1, 2, 3)), "|", sum("visual" in b for b in q), "se mexem;", sum(b.get("olhar", 0) > 0 for b in q), "percebem o olhar;", sum("historia" in b for b in q), "da história")
