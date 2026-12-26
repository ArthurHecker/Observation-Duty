"""Roupas de verdade nas figuras: as peças prontas do MakeHuman (CC0; tools/arte/roupas.py) presas ao corpo em qualquer pose, com as dobras da foto.
    sem = por_baixo("male_elegantsuit01")          # os pontos do corpo que a roupa cobre (não se desenham: nada de pele furando o pano)
    traje(H, "male_elegantsuit01", v)              # a roupa, já na pose de H
Frente +X, esquerda +Y no corpo (V0); na cena a frente vira −Y."""
from base import *
import numpy as np
import mhumano as MH
import carne
from carne import R_BASE, _img, _n

_PECA = {}


def _peca(nome):
    """O que a peça é (malha, costuras da foto) e onde cada ponto dela se prende no corpo."""
    if nome in _PECA: return _PECA[nome]
    uv, f, fu, li, esc, tira, onde = [], [], [], [], {}, set(), ""
    for l in MH._file(f"clothes/{nome}.obj").splitlines():
        if l.startswith("vt "): uv.append([float(x) for x in l.split()[1:3]])
        elif l.startswith("f "): q = [t.split("/") for t in l.split()[1:]]; f.append([int(t[0]) - 1 for t in q]); fu.append([int(t[1]) - 1 for t in q])
    for l in MH._file(f"clothes/{nome}.mhclo").splitlines():
        p = l.split("#")[0].split()
        if not p: continue
        if p[0] in ("x_scale", "y_scale", "z_scale"): esc[p[0][0]] = (int(p[1]), int(p[2]), float(p[3])); continue
        if p[0] in ("verts", "delete_verts"): onde = p[0]; continue
        if not p[0].lstrip("-").replace(".", "").isdigit(): onde = ""; continue
        if onde == "verts": li.append([float(x) for x in p] if len(p) == 9 else [float(p[0])] * 3 + [1, 0, 0, 0, 0, 0])
        elif onde == "delete_verts":
            k = 0; q = [x for x in p]
            while k < len(q):
                if k + 2 < len(q) and q[k + 1] == "-": tira.update(range(int(q[k]), int(q[k + 2]) + 1)); k += 3
                else: tira.add(int(q[k])); k += 1
    _PECA[nome] = dict(li=np.array(li), uv=np.array(uv), f=f, fu=fu, esc=esc, tira=tira); return _PECA[nome]


def por_baixo(*nomes): return set().union(*(_peca(n)["tira"] for n in nomes))


def _prende(H, P):
    """Os pontos da peça no corpo em pé e o peso de cada osso neles (o mesmo do ponto do corpo onde ela encosta)."""
    li = P["li"]; i = li[:, :3].astype(int); w = li[:, 3:6]; V0 = H.V0; p = (V0[i] * w[:, :, None]).sum(1); eixo = {"x": 1, "y": 2, "z": 0}
    for k, e in enumerate("xyz"): a, b, dm = P["esc"][e]; p[:, eixo[e]] += li[:, 6 + k] * abs(V0[a][eixo[e]] - V0[b][eixo[e]]) / dm
    q = np.clip(w, 0, None); q /= q.sum(1, keepdims=True) + 1e-9; B = MH.base(); n = len(V0); pes = {}; tot = np.zeros(len(i))
    for o, (idx, wo) in B["w"].items():
        d = np.zeros(n); d[idx] = wo; x = (d[i] * q).sum(1)
        if x.max() > 1e-4: pes[o] = x; tot += x
    return p, pes, np.where(tot > 1e-6, tot, 1.0)


def _media(nome, uv):
    """O cinza médio da foto nos pontos uv (n × 2), em luz linear."""
    ch = "foto_" + nome
    if ch not in _PECA: im = bpy.data.images.load(os.path.join(carne.MHD, f"roupa_{nome}_c.jpg"), check_existing=True); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); _PECA[ch] = ((a.reshape(h, w, 4)[..., :3] ** 2.2) @ np.array([0.30, 0.59, 0.11], np.float32))
    a = _PECA[ch]; h, w = a.shape; return float(a[(uv[:, 1] % 1 * (h - 1)).astype(int), (uv[:, 0] % 1 * (w - 1)).astype(int)].mean())


def pano_foto(nome, alvo=None, media=1.0, cor=0.4, suja=0.35, rugos=0.88, relevo=1.0, liso_=0.0):
    """A foto do pano. alvo = a cor que o pano deve ter (a foto entra só com as dobras, as costuras e a trama); sem alvo, fica a cor da foto (cor = quanto dela). liso_ = quanto apagar das listras e da estampa (0 a 1). suja = poeira, terra e manchas de tempo."""
    import base
    ch = f"pano_{nome}_{alvo}_{media:.3f}_{cor}_{suja}_{liso_}"
    if ch in base._mats: return base._mats[ch]
    m, nt, N, L, b = novo_mat(ch[:60]); uv = N.new("ShaderNodeUVMap").outputs[0]; o = coord(nt, "Object"); g = _n(nt, "ShaderNodeGamma", e_Gamma=2.2); L.new(_img(nt, f"roupa_{nome}_c.jpg", uv, True), g.inputs[0])
    hs = _n(nt, "ShaderNodeHueSaturation", e_Saturation=0.0 if alvo else cor); L.new(mistura(nt, g.outputs[0], (max(media, 0.004),) * 3, liso_, "MIX") if liso_ else g.outputs[0], hs.inputs["Color"]); c = mistura(nt, hs.outputs[0], tuple(x / max(media, 0.004) for x in alvo), 1.0) if alvo else hs.outputs[0]
    if suja:
        c = mistura(nt, c, mistura(nt, c, (0.55, 0.47, 0.36), 1.0), rampa(nt, ruido(nt, o, 5.0, 8, 0.72, 0.6), 0.40, 0.66), "MIX"); c = mistura(nt, c, (0.20, 0.175, 0.14), rampa(nt, ruido(nt, o, 26, 8, 0.75), 0.54, 0.78, (0, 0, 0), (suja * 0.55,) * 3), "MIX")
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rugos; b.inputs["Specular IOR Level"].default_value = 0.22; b.inputs["Sheen Weight"].default_value = 0.25; b.inputs["Sheen Roughness"].default_value = 0.6
    f = _n(nt, "ShaderNodeBump", e_Strength=0.35, e_Distance=0.004); L.new(ruido(nt, o, 240, 4, 0.7), f.inputs["Height"])
    if os.path.exists(os.path.join(carne.MHD, f"roupa_{nome}_n.jpg")): nm = _n(nt, "ShaderNodeNormalMap", e_Strength=relevo); L.new(_img(nt, f"roupa_{nome}_n.jpg", uv), nm.inputs["Color"]); L.new(nm.outputs[0], f.inputs["Normal"])
    else: f2 = _n(nt, "ShaderNodeBump", e_Strength=0.5 * relevo * (1 - liso_), e_Distance=0.006); L.new(g.outputs[0], f2.inputs["Height"]); L.new(f2.outputs[0], f.inputs["Normal"])      # sem mapa de relevo: a própria foto diz onde é fundo
    L.new(f.outputs[0], b.inputs["Normal"]); base._mats[ch] = m; return m


def _partes(P, p):
    """As peças soltas da roupa (jaqueta, camisa, calça…): para cada face, o número da sua; e, por número, a altura média e a área.
    Camisa e calça numa malha só: quem separa são as costuras da foto (sem isso as duas saíam da mesma cor, e de longe a pessoa parecia sem roupa)."""
    if "partes" in P: return P["partes"]
    def soltas(F, n):
        pai = np.arange(n)
        def raiz(i):
            while pai[i] != i: pai[i] = pai[pai[i]]; i = pai[i]
            return i
        for f in F:
            for k in f[1:]: a, b_ = raiz(f[0]), raiz(k); pai[b_] = a
        r = np.array([raiz(f[0]) for f in F]); q = sorted(set(r), key=lambda k: -(r == k).sum()); num = {k: i for i, k in enumerate(q)}; return np.array([num[k] for k in r])
    r = soltas(P["f"], len(p))
    if (r == 0).mean() > 0.9: r = soltas(P["fu"], len(P["uv"]))
    z = np.array([p[f, 2].mean() for f in P["f"]]); P["partes"] = (r, {i: (float(z[r == i].mean()), int((r == i).sum())) for i in range(r.max() + 1)}); return P["partes"]


def _alisa(P, viz, n, k=0.6):
    """Média com os vizinhos, n vezes (viz = pares de pontos ligados)."""
    a, b = viz; g = np.maximum(np.bincount(a, minlength=len(P)), 1)[:, None]
    for _ in range(n): m = np.zeros_like(P); np.add.at(m, a, P[b]); P = P + (m / g - P) * k
    return P


def _eixos(P, f3, viz1):
    """Três eixos em cada ponto: a normal da malha e a direção de um vizinho."""
    q = np.cross(P[f3[:, 1]] - P[f3[:, 0]], P[f3[:, 2]] - P[f3[:, 0]]); n = np.zeros_like(P); [np.add.at(n, f3[:, k], q) for k in range(3)]; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
    t = P[viz1] - P; t -= (t * n).sum(1, keepdims=True) * n; t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12; return np.stack([n, t, np.cross(n, t)], 2)


def corrige(em_pe, pose, faces, voltas=14):
    """Desfaz o que as juntas espremem: alisa a pose e devolve a cada ponto o detalhe que ele tinha em pé, no eixo novo dele."""
    ar = {(a, b) for f in faces for a, b in zip(f, f[1:] + f[:1])}; ar = np.array(sorted(ar | {(b, a) for a, b in ar})); viz = (ar[:, 0], ar[:, 1]); f3 = np.array([(f[0], f[k], f[k + 1]) for f in faces for k in range(1, len(f) - 1)]); v1 = np.arange(len(em_pe)); v1[ar[::-1, 0]] = ar[::-1, 1]
    A, B = _alisa(em_pe, viz, voltas), _alisa(pose, viz, voltas); d = np.einsum("nji,nj->ni", _eixos(A, f3, v1), em_pe - A); return B + np.einsum("nij,nj->ni", _eixos(B, f3, v1), d)


def _colo(H, p, q, faces, voltas=260):
    """De coxa dobrada, a braguilha e as presilhas da calça se amontoavam no colo: ali o pano vira uma pele esticada entre a cintura e as duas coxas."""
    a, b = (H.J[H.bones[o]["head"]] for o in ("upperleg01.L", "lowerleg01.L")); R = H.M["root"][:3, :3] / np.linalg.norm(H.M["root"][:3, 0]); d0 = R @ (np.array(b, float) - a); dobra = 0.0
    for l in ("L", "R"): d1 = H.joint("lowerleg01." + l) - H.joint("upperleg01." + l); dobra = max(dobra, math.degrees(math.acos(max(-1.0, min(1.0, d0 @ d1 / np.linalg.norm(d0) / np.linalg.norm(d1))))))
    us = np.array(sorted({k for f in faces for k in f})); meio = us[(np.abs(p[us, 1]) < 0.014) & (np.abs(p[us, 2] - a[2]) < 0.16)]
    if dobra < 40 or not len(meio): return q
    zc = p[meio, 2].min(); m = np.zeros(len(p), bool); m[us] = (np.abs(p[us, 1]) < 0.080) & (p[us, 2] > zc - 0.05) & (p[us, 2] < zc + 0.135) & (p[us, 0] > a[0] - 0.02)
    ar = {(x, y) for f in faces for x, y in zip(f, f[1:] + f[:1])}; ar = np.array([k for k in ar | {(y, x) for x, y in ar} if m[k[0]]]); x, y = ar[:, 0], ar[:, 1]; g = np.maximum(np.bincount(x, minlength=len(p)), 1); q = q.copy()
    for _ in range(voltas): n = np.stack([np.bincount(x, q[y, k], len(p)) for k in range(3)], 1) / g[:, None]; q[m] = n[m]
    return q


def traje(H, nome, pai=None, solta=0.0, sub=1, alisa=14, so=None, amassa=0.004, cima=None, baixo=None, corte=None, pecas=("cima", "baixo"), **k):
    """A peça na pose de H. solta = quanto se afasta do corpo; amassa = altura das dobras miúdas; so(p) escolhe as faces pela posição em pé.
    cima, baixo = a cor do que se veste em cima e das calças (sem elas, a cor da foto). corte = altura, em pé, que separa as duas quando são uma peça só. pecas = só a de cima, só a de baixo ou as duas."""
    P = _peca(nome); p, pes, tot = _prende(H, P); q = np.zeros_like(p)
    for o, w in pes.items(): M = H.M[o]; q += (w / tot)[:, None] * (p @ M[:3, :3].T + M[:3, 3])
    if alisa: q = corrige(p, q, P["f"], alisa)
    r, info = _partes(P, p); quadril = float(H.J[H.bones["root"]["head"]][2]); grupo = {"cima": [], "baixo": []}
    for i, f in enumerate(P["f"]):
        if so and not all(so(p[k_]) for k_ in f): continue
        grupo["baixo" if (p[f, 2].mean() < corte if corte else info[r[i]][0] < quadril - 0.06) else "cima"].append(i)
    if grupo["baixo"]: q = _colo(H, p, q, [P["f"][i] for i in grupo["baixo"]])
    Q = (R_BASE @ q.T).T; saida = []
    for qual, fs in grupo.items():
        if not fs or qual not in pecas: continue
        us = sorted({j for i in fs for j in P["f"][i]}); mp = {j: n_ for n_, j in enumerate(us)}; o = malha("traje_" + qual, [tuple(Q[j]) for j in us], [tuple(mp[j] for j in P["f"][i]) for i in fs], None, True, pai); uv = P["uv"][[x for i in fs for x in P["fu"][i]]]; o.data.uv_layers.new(name="UVMap").data.foreach_set("uv", uv.astype(np.float32).ravel()); alvo = cima if qual == "cima" else baixo
        if solta: d = o.modifiers.new("solta", "DISPLACE"); d.strength = solta; d.mid_level = 0
        if sub: s = o.modifiers.new("sub", "SUBSURF"); s.levels = s.render_levels = sub
        if amassa: t = bpy.data.textures.new("amassa", "CLOUDS"); t.noise_scale = 0.09; t.noise_depth = 3; d = o.modifiers.new("amassa", "DISPLACE"); d.texture = t; d.texture_coords = "LOCAL"; d.strength = amassa * 2; d.mid_level = 0.5
        e = o.modifiers.new("esp", "SOLIDIFY"); e.thickness = 0.003; e.offset = 1; o.data.materials.clear(); o.data.materials.append(pano_foto(nome, alvo, _media(nome, uv) if alvo else 1.0, **k)); saida.append(o)
    return saida
