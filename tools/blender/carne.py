"""Carne e osso das figuras: pele de foto, olhos molhados, dentes, órbitas e faces fundas, cabelo fio a fio. Tudo do MakeHuman em CC0 (peles: tools/arte/peles.py).
gente.py usa isto por baixo das funções de sempre: pele_mat, corpo_malha, olhos, cabelo, cachos. Medidas no corpo em pé (V0): frente +X, esquerda +Y, cima +Z."""
from base import *
import numpy as np
import mhumano as MH

MHD = MH.DATA
R_BASE = np.array([[0, 1, 0], [-1, 0, 0], [0, 0, 1]], float)
PELES = {}                                                                             # nome do material → (cor, veias, rugosidade)
CAVA = {"pele_velha": 0.85, "pele_cal": 1.0, "pele_defunto": 0.62, "pele_retrato": 1.0, "pele_lisa": 0.0}     # quanto as órbitas e as faces são fundas; quem está vivo: 0,08
COR_DE_VIVO = {"pele_viva": 0.95, "pele_homem": 0.95, "pele_celia": 0.95}                 # quanto da cor da pele fica; os outros são pálidos
OLHOS = {                                                                              # pupila, íris por dentro, íris por fora, borda, branco do olho, tamanho da pupila
    "viva": ((0.008, 0.007, 0.006), (0.085, 0.050, 0.026), (0.16, 0.10, 0.055), (0.03, 0.02, 0.015), (0.55, 0.50, 0.46), 0.20),
    "morta": ((0.20, 0.205, 0.21), (0.34, 0.35, 0.355), (0.40, 0.41, 0.41), (0.21, 0.21, 0.21), (0.46, 0.43, 0.39), 0.17),
    "ela": ((0.010, 0.010, 0.010), (0.46, 0.47, 0.47), (0.52, 0.53, 0.53), (0.20, 0.20, 0.20), (0.50, 0.48, 0.45), 0.085)}


def quem(H):
    s = H.spec; a, m = float(s.get("age", 25)), float(s.get("male", 0)) > 0.5
    return ("velho" if m else "velha") if a >= 58 else (("homem" if m else "mulher") if a >= 34 else ("moco" if m else "moca"))


def _img(nt, arq, uv, cor=False):
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(os.path.join(MHD, arq), check_existing=True); t.image.colorspace_settings.name = "Non-Color"; t.interpolation = "Cubic" if cor else "Linear"; nt.links.new(uv, t.inputs["Vector"]); return t.outputs["Color"]


def _n(nt, tipo, **k):
    o = nt.nodes.new(tipo)
    for a, b in k.items():
        if a.startswith("e_"): o.inputs[a[2:].replace("_", " ")].default_value = b
        else: setattr(o, a, b)
    return o


def pele(nome, tipo):
    """A pele de foto na cor pedida: rugas, poros, manchas, veias por baixo e luz que entra na carne. O atributo "fundo" da malha escurece as órbitas, as faces e o fundo da boca."""
    import base
    chave = f"{nome}_{tipo}"
    if chave in base._mats: return base._mats[chave]
    cor, veias, rugos = PELES[nome]; m, nt, N, L, b = novo_mat(chave); uv = N.new("ShaderNodeUVMap").outputs[0]; v = coord(nt, "Object")
    g = _n(nt, "ShaderNodeGamma", e_Gamma=2.2); L.new(_img(nt, f"pele_{tipo}.jpg", uv, True), g.inputs[0]); h = _n(nt, "ShaderNodeHueSaturation", e_Saturation=COR_DE_VIVO.get(nome, 0.42)); L.new(g.outputs[0], h.inputs["Color"])
    c = mistura(nt, h.outputs[0], tuple(2.0 * x for x in cor), 1.0)
    c = mistura(nt, c, rampa(nt, ruido(nt, v, 9, 8, 0.65), 0.34, 0.66, (0.70, 0.65, 0.64), (1.12, 1.1, 1.08)), 0.35 + 0.55 * veias)                             # manchas largas
    c = mistura(nt, c, rampa(nt, ruido(nt, v, 55, 3, 0.5), 0.30, 0.42, (0.62, 0.52, 0.46), (1, 1, 1)), 0.55 * min(1, veias + 0.15))                          # pintas da idade
    d = _n(nt, "ShaderNodeVectorMath", operation="ADD"); L.new(v, d.inputs[0]); q = _n(nt, "ShaderNodeTexNoise", e_Scale=16.0, e_Detail=3.0); L.new(v, q.inputs["Vector"]); s = _n(nt, "ShaderNodeVectorMath", operation="SCALE"); s.inputs["Scale"].default_value = 0.055; L.new(q.outputs["Color"], s.inputs[0]); L.new(s.outputs[0], d.inputs[1])
    vo = _n(nt, "ShaderNodeTexVoronoi", feature="DISTANCE_TO_EDGE", e_Scale=17.0); L.new(d.outputs[0], vo.inputs["Vector"]); fio = rampa(nt, vo.outputs["Distance"], 0.010, 0.075, (1, 1, 1), (0, 0, 0)); fio = mistura(nt, fio, rampa(nt, ruido(nt, v, 7, 3, 0.5), 0.42, 0.62), 1.0)
    k = _n(nt, "ShaderNodeMath", operation="MULTIPLY"); L.new(fio, k.inputs[0]); k.inputs[1].default_value = 0.62 * veias; c = mistura(nt, c, mistura(nt, c, (0.50, 0.56, 0.66), 1.0), k.outputs[0], "MIX")
    at = _n(nt, "ShaderNodeAttribute", attribute_name="fundo"); c = mistura(nt, c, mistura(nt, c, (0.075, 0.060, 0.060), 1.0), at.outputs["Fac"], "MIX")
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = rugos; b.inputs["Specular IOR Level"].default_value = 0.38
    b.inputs["Subsurface Weight"].default_value = 0.14; b.inputs["Subsurface Radius"].default_value = (1.0, 0.36, 0.20); b.inputs["Subsurface Scale"].default_value = 0.010
    b1 = _n(nt, "ShaderNodeBump", e_Strength=0.75, e_Distance=0.0024); L.new(_img(nt, f"pele_{tipo}_r.jpg", uv), b1.inputs["Height"]); b2 = _n(nt, "ShaderNodeBump", e_Strength=0.30, e_Distance=0.0012); L.new(ruido(nt, v, 95, 4), b2.inputs["Height"]); L.new(b1.outputs[0], b2.inputs["Normal"]); L.new(b2.outputs[0], b.inputs["Normal"])
    base._mats[chave] = m; return m


def _olhos0(H):
    """No corpo em repouso: centro e raio de cada olho."""
    B = MH.base(); r = []
    for g in ("helper-l-eye", "helper-r-eye"): P = H.V0[sorted({i for f in B["f"][g] for i in f})]; c = (P.min(0) + P.max(0)) / 2; r.append((c, float(np.linalg.norm(P - c, axis=1).mean())))
    return r


def _boca():
    """Vértices de dentro da boca: os que a folha da pele põe na mancha vermelha."""
    B = MH.base()
    if "dentro" not in B:
        s = set()
        for f, u in zip(B["f"]["body"], B["fuv"]["body"]):
            for i, k in zip(f, u):
                a, b = B["uv"][k]
                if 0.745 < a < 0.940 and b < 0.150: s.add(i)
        B["dentro"] = np.array(sorted(s), int)
    return B["dentro"]


def relevo(H, cava):
    """(deslocamento no corpo em repouso, quanto cada ponto é fundo): órbitas, têmporas e faces de quem já morreu."""
    V = H.V0; n = len(V); D = np.zeros((n, 3)); F = np.zeros(n); idx = MH.B_body_idx(); idx = np.array(idx); P = V[idx]; el = _olhos0(H); r = (el[0][1] + el[1][1]) / 2; f = np.zeros(len(idx)); d = np.zeros((len(idx), 3))
    for (c, _), s in zip(el, (1, -1)):
        x, y, z = (P - c).T; na_frente = np.clip((x + 1.6 * r) / (1.2 * r), 0, 1); o = np.exp(-((y / (1.45 * r)) ** 2 + ((z - 0.10 * r) / (1.30 * r)) ** 2) ** 1.35) * na_frente
        an = np.exp(-(((np.hypot(y / 1.15, z)) - 1.45 * r) / (0.62 * r)) ** 2) * na_frente; f += o * 0.95 * cava + 0.10 * an * cava; d[:, 0] -= an * 0.42 * r * cava
        b = np.exp(-(((y - s * 0.95 * r) / (1.45 * r)) ** 2 + ((z + 3.1 * r) / (1.7 * r)) ** 2)) * na_frente; f += 0.34 * b * cava; d[:, 1] -= s * b * 0.30 * r * cava; d[:, 0] -= b * 0.34 * r * cava
        t = np.exp(-(((y - s * 1.75 * r) / (1.2 * r)) ** 2 + ((z - 0.9 * r) / (1.5 * r)) ** 2)); f += 0.20 * t * cava; d[:, 1] -= s * t * 0.22 * r * cava
    F[idx] = np.clip(f, 0, 1); D[idx] = d; F[_boca()] = 1.0; return D, F


def olho_mat(jeito):
    import base
    nome = "olho_" + jeito
    if nome in base._mats: return base._mats[nome]
    pu, i1, i2, bo, br, tp = OLHOS[jeito]; m, nt, N, L, b = novo_mat(nome); v = coord(nt, "Generated"); s = _n(nt, "ShaderNodeSeparateXYZ"); L.new(v, s.inputs[0])
    d = _n(nt, "ShaderNodeVectorMath", operation="DISTANCE"); cx = _n(nt, "ShaderNodeCombineXYZ"); L.new(s.outputs[0], cx.inputs[0]); L.new(s.outputs[1], cx.inputs[1]); L.new(cx.outputs[0], d.inputs[0]); d.inputs[1].default_value = (0.5, 0.5, 0); k = _n(nt, "ShaderNodeMath", operation="MULTIPLY"); k.inputs[1].default_value = 2.0; L.new(d.outputs["Value"], k.inputs[0])
    r = N.new("ShaderNodeValToRGB"); e = r.color_ramp.elements; pts = [(0.0, pu), (tp, pu), (tp + 0.035, i1), (0.40, i2), (0.475, bo), (0.545, br), (1.0, tuple(x * 0.72 for x in br))]; e[0].position, e[0].color = 0.0, (*pu, 1); e[1].position, e[1].color = 1.0, (*pts[-1][1], 1)
    for p, c in pts[1:-1]: q = e.new(p); q.color = (*c, 1)
    L.new(k.outputs[0], r.inputs[0]); fr = _n(nt, "ShaderNodeMath", operation="GREATER_THAN"); L.new(s.outputs[2], fr.inputs[0]); fr.inputs[1].default_value = 0.5; c = mistura(nt, br, r.outputs[0], fr.outputs[0], "MIX")
    o = coord(nt, "Object"); ve = mistura(nt, rampa(nt, ruido(nt, o, 260, 6, 0.72, 1.5), 0.52, 0.60), rampa(nt, k.outputs[0], 0.52, 0.80), 1.0); c = mistura(nt, c, mistura(nt, c, (0.62, 0.30, 0.26), 1.0), ve, "MIX")      # vasinhos no branco
    ri = _n(nt, "ShaderNodeTexNoise", e_Scale=520.0, e_Detail=2.0); L.new(o, ri.inputs["Vector"]); c = mistura(nt, c, rampa(nt, ri.outputs["Fac"], 0.3, 0.7, (0.72, 0.72, 0.72), (1.2, 1.2, 1.2)), 0.6)
    L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.07 if jeito != "morta" else 0.16; b.inputs["Specular IOR Level"].default_value = 0.62; base._mats[nome] = m; return m


def olhos(H, pai=None, brilho=0.0, nome="olhos", jeito=None, fundo=None, para=None):
    """Globos de verdade nas órbitas. jeito: viva, morta (leitoso) ou ela (íris quase branca, pupila de alfinete). brilho > 0: no infravermelho a pupila devolve a luz da câmera. para = direção do olhar no corpo (frente +X)."""
    B = MH.base(); V = (R_BASE @ H.skin().T).T; M_ = H.M["head"][:3, :3]; d0 = R_BASE @ (M_ @ np.array([1.0, 0, 0])); esc = np.linalg.norm(d0); d0 = d0 / esc; dn = d0 if para is None else R_BASE @ np.asarray(para, float); dn = Vector(dn / np.linalg.norm(dn))
    cv = getattr(H, "cava", 0.08); jeito = jeito or ("ela" if brilho >= 8.5 and cv > 0.7 else ("morta" if cv > 0.5 else "viva")); fundo = (0.10 + 0.16 * cv) if fundo is None else fundo; o = None
    for g in ("helper-l-eye", "helper-r-eye"):
        P = V[sorted({i for f_ in B["f"][g] for i in f_})]; c = (P.min(0) + P.max(0)) / 2; r = float(np.linalg.norm(P - c, axis=1).mean()); c = c - d0 * r * fundo
        o = bola(r * 1.0, c[0], c[1], c[2], olho_mat(jeito), pai=pai, seg=36, nome=nome); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = dn.to_track_quat("Z", "Y")
        p = bola(r * 0.15, c[0], c[1], c[2], liso("pupila", (0.01, 0.01, 0.01), 0.1, brilho=0.8), pai=pai, seg=6, nome="pupila")                                      # escondida dentro do globo: diz para que lado sai o brilho (elenco.py)
        if brilho: q = Vector(c) + dn * r * 1.10; b = bola(r * 0.30, q.x, q.y, q.z, brilho_mat("olho_ir", brilho), pai=pai, seg=10); b.lightgroup = "ir"; b.visible_shadow = False
    return o


def arregala(H, k=1.0):
    """Abre as pálpebras: o branco aparece por cima e por baixo da íris."""
    for l in ("L", "R"):
        for o, s in (("orbicularis03", -13), ("orbicularis04", 8)):
            if f"{o}.{l}" in H.bones: lat = H.M["head"][:3, :3] @ np.array([0, 1.0, 0]); H.rotate(f"{o}.{l}", MH._rot(tuple(lat / np.linalg.norm(lat)), math.radians(s * k)))


_DENTES = {}


def dentes(H, pai=None, cor=(0.60, 0.53, 0.40)):
    """A dentadura do MakeHuman, presa aos ossos: a de cima na cabeça, a de baixo no queixo."""
    if not _DENTES:
        vs, uv, f, fu, li = [], [], [], [], []
        for l in MH._file("teeth/teeth_base.obj").splitlines():
            if l.startswith("v "): vs.append(1)
            elif l.startswith("vt "): uv.append([float(x) for x in l.split()[1:3]])
            elif l.startswith("f "): q = [t.split("/") for t in l.split()[1:]]; f.append([int(t[0]) - 1 for t in q]); fu.append([int(t[1]) - 1 for t in q])
        esc = {}; dentro = False
        for l in MH._file("teeth/teeth_base.mhclo").splitlines():
            p = l.split()
            if not p: continue
            if p[0] in ("x_scale", "y_scale", "z_scale"): esc[p[0][0]] = (int(p[1]), int(p[2]), float(p[3]))
            elif p[0] == "verts": dentro = True
            elif dentro and len(p) == 9: li.append([float(x) for x in p])
            elif dentro and not p[0].lstrip("-").isdigit(): break
        _DENTES.update(li=np.array(li), uv=np.array(uv), f=f, fu=fu, esc=esc)
    D = _DENTES; li = D["li"]; i = li[:, :3].astype(int); w = li[:, 3:6]; V0 = H.V0; p = (V0[i] * w[:, :, None]).sum(1); eixo = {"x": 1, "y": 2, "z": 0}
    for k, e in enumerate("xyz"): a, b, dm = D["esc"][e]; p[:, eixo[e]] += li[:, 6 + k] * abs(V0[a][eixo[e]] - V0[b][eixo[e]]) / dm
    dom = MH.base()["dom"]; baixo = np.array([str(dom[a]).startswith(("jaw", "tongue")) for a in i[:, 0]]); q = np.empty_like(p)
    for s, o in ((baixo, "jaw"), (~baixo, "head")): M = H.M[o]; q[s] = p[s] @ M[:3, :3].T + M[:3, 3]
    q = (R_BASE @ q.T).T; me = bpy.data.meshes.new("dentes"); me.from_pydata([tuple(x) for x in q], [], D["f"]); u = me.uv_layers.new(name="UVMap"); u.data.foreach_set("uv", D["uv"][[k for f in D["fu"] for k in f]].astype(np.float32).ravel()); me.update()
    o = bpy.data.objects.new("dentes", me); bpy.context.scene.collection.objects.link(o); o.parent = pai; me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); import base
    if "dente" not in base._mats:
        m, nt, N, L, b = novo_mat("dente"); g = _n(nt, "ShaderNodeGamma", e_Gamma=2.2); L.new(_img(nt, "dentes.jpg", N.new("ShaderNodeUVMap").outputs[0], True), g.inputs[0]); c = mistura(nt, g.outputs[0], cor, 1.0); c = mistura(nt, c, rampa(nt, ruido(nt, coord(nt, "Object"), 130, 4, 0.6), 0.35, 0.6, (0.42, 0.34, 0.24), (1, 1, 1)), 0.7); L.new(c, b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.22; b.inputs["Specular IOR Level"].default_value = 0.5; base._mats["dente"] = m
    me.materials.append(base._mats["dente"]); return o


# ── cabelo ─────────────────────────────────────────────────────────
def feixe(P, rng, filhos=5, solta=0.0075, junta=0.35, onda=0.0022, curto=0.72):
    """Cada mecha (n × m × 3) vira um feixe de fios: soltos na raiz, juntos na ponta, cada um com o seu comprimento."""
    n, m, _ = P.shape; t = np.linspace(0, 1, m); out = [P]
    for _k in range(filhos - 1):
        c = rng.uniform(curto, 1.02, (n, 1)) * t[None] * (m - 1); c = np.minimum(c, m - 1.001); i = c.astype(int); f = (c - i)[..., None]; ln = np.arange(n)[:, None]; Q = P[ln, i] * (1 - f) + P[ln, i + 1] * f
        o = rng.normal(0, 1, (n, 1, 3)); o *= solta * rng.uniform(0.25, 1.0, (n, 1, 1)) / (np.linalg.norm(o, axis=2, keepdims=True) + 1e-9); s = 1 - (1 - junta) * np.clip(t * 1.5, 0, 1)[None, :, None]
        a, b = rng.normal(0, 1, (n, 1, 3)), rng.normal(0, 1, (n, 1, 3)); fr, fa = rng.uniform(5, 16, (n, 1, 1)), rng.uniform(0, 6.3, (n, 1, 1)); T = t[None, :, None]; out.append(Q + o * s + (a * np.sin(fr * T + fa) + b * np.cos(fr * 0.7 * T + fa)) * onda * T ** 0.6)
    return np.concatenate(out, 0)


def fitas(P, larg, mat, rng, frente=None, nome="cabelo", pai=None, ponta=0.15):
    """Os fios (n × m × 3) como cabelo de verdade (curvas), finos na ponta. larg = raio na raiz."""
    n, m, _ = P.shape; cv = bpy.data.hair_curves.new(nome); cv.add_curves([m] * n); cv.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()); w = larg * (1 - (1 - ponta) * np.linspace(0, 1, m)[None] ** 2) * rng.uniform(0.55, 1.25, (n, 1))
    a = cv.attributes.get("radius") or cv.attributes.new("radius", "FLOAT", "POINT"); a.data.foreach_set("value", w.astype(np.float32).ravel()); cv.materials.append(mat); o = bpy.data.objects.new(nome, cv); bpy.context.scene.collection.objects.link(o); o["fio"] = m
    if pai is not None: o.parent = pai
    return o


def brilho_mat(nome, forca):
    """Só soma luz: nas outras camadas (abajur, rua) não há bolinha preta na frente do olho."""
    import base
    if nome in base._mats: return base._mats[nome]
    m = bpy.data.materials.new(nome); m.use_nodes = True; nt = m.node_tree; N = nt.nodes; N.clear(); o = N.new("ShaderNodeOutputMaterial"); s = N.new("ShaderNodeAddShader"); t = N.new("ShaderNodeBsdfTransparent"); e = N.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = forca
    nt.links.new(t.outputs[0], s.inputs[0]); nt.links.new(e.outputs[0], s.inputs[1]); nt.links.new(s.outputs[0], o.inputs[0]); base._mats[nome] = m; return m


def couro(H, folga_testa=0.62, lado_=0.30, nuca=-0.45, careca=0.0):
    """Faces do couro cabeludo no corpo em repouso: em cima e atrás; na frente, só acima da testa."""
    B = MH.base(); V0 = H.V0; ez = np.mean([c for c, _ in _olhos0(H)], 0); idx = np.array([i for i in MH.B_body_idx() if MH._cat(B["dom"][i]) == "head"]); h = V0[idx]; alt = h[:, 2].max() - ez[2]; xm = (h[:, 0].min() + h[:, 0].max()) / 2; rx = (h[:, 0].max() - h[:, 0].min()) / 2
    lim = ez[2] + alt * np.where(h[:, 0] > xm + rx * 0.35, folga_testa, np.where(h[:, 0] > xm - rx * 0.1, lado_, nuca)); ok = set(idx[(h[:, 2] > lim) & (h[:, 2] < ez[2] + alt * (2 - careca))]); return [f for f in B["f"]["body"] if all(i in ok for i in f)]


def touca(H, mat, pai=None, testa=0.70, lado_=0.40, nuca=-0.40, careca=0.0, nome="couro_c"):
    """O couro cabeludo da cor do cabelo, logo abaixo dos fios: sem ele, a pele clara aparecia entre as mechas."""
    V = (R_BASE @ H.skin().T).T; fs = couro(H, testa, lado_, nuca, careca)
    if not fs: return None
    us = sorted({i for f in fs for i in f}); mp = {i: k for k, i in enumerate(us)}; o = malha(nome, [tuple(V[i]) for i in us], [tuple(mp[i] for i in f) for f in fs], mat, True, pai); o.data.update(); no = np.empty(len(us) * 3, np.float32); o.data.vertices.foreach_get("normal", no); o.data.vertices.foreach_set("co", (V[us] + no.reshape(-1, 3) * 0.0016).astype(np.float32).ravel()); o.data.update(); return o


def _acima(H, P, testa, lado_, nuca):
    """Quanto cada ponto do corpo em repouso está acima da linha do cabelo (em alturas de testa): a mesma linha de couro(), só que curva, sem os degraus das faces."""
    V0 = H.V0; B = MH.base(); ez = np.mean([c for c, _ in _olhos0(H)], 0); idx = np.array([i for i in MH.B_body_idx() if MH._cat(B["dom"][i]) == "head"]); h = V0[idx]; alt = h[:, 2].max() - ez[2]; xm = (h[:, 0].min() + h[:, 0].max()) / 2; rx = (h[:, 0].max() - h[:, 0].min()) / 2
    s = lambda a: (lambda t: t * t * (3 - 2 * t))(np.clip(a / 0.34 + 0.5, 0, 1)); u = (P[:, 0] - xm) / rx; y = np.abs(P[:, 1]) / (np.abs(h[:, 1]).max() + 1e-6)
    return (P[:, 2] - ez[2]) / alt - (nuca + (lado_ - nuca) * s(u + 0.1) + (testa + 0.10 * y ** 2 - lado_) * s(u - 0.35))


def _raizes(H, faces, n, rng, linha=None):
    """n pontos sorteados pela área nas faces do couro, já na pose: (ponto, normal). linha = (testa, lado, nuca): só fica quem está acima dela, com a beira desfiada."""
    V = (R_BASE @ H.skin().T).T; t = np.array([[f[0], f[k], f[k + 1]] for f in faces for k in range(1, len(f) - 1)]); a, b, c = V[t[:, 0]], V[t[:, 1]], V[t[:, 2]]; nr = np.cross(b - a, c - a); ar = np.linalg.norm(nr, axis=1); i = rng.choice(len(t), n, p=ar / ar.sum()); u = rng.random((n, 2)); u = np.where(u.sum(1, keepdims=True) > 1, 1 - u, u); p = a[i] + (b[i] - a[i]) * u[:, :1] + (c[i] - a[i]) * u[:, 1:]; q = nr[i] / (ar[i][:, None] + 1e-12); cen = V[np.unique(t)].mean(0); q *= np.sign(((p - cen) * q).sum(1, keepdims=True))
    if linha is not None:
        W = H.V0; a, b, c = W[t[:, 0]], W[t[:, 1]], W[t[:, 2]]; f = _acima(H, a[i] + (b[i] - a[i]) * u[:, :1] + (c[i] - a[i]) * u[:, 1:], *linha) > rng.normal(0.02, 0.035, n); p, q = p[f], q[f]
    return p, q


def eixos(H): M_ = H.M["head"][:3, :3]; M_ = M_ / np.linalg.norm(M_[:, 0]); return [R_BASE @ (M_ @ np.array(e, float)) for e in ((1, 0, 0), (0, 1, 0), (0, 0, 1))]


def curto(H, mat, pai=None, n=9000, comp=(0.014, 0.030), careca=0.0, semente=4, nome="cabelo_c"):
    """Cabelo de homem, penteado para trás e para os lados."""
    touca(H, mat, pai, 0.68, 0.22, -0.55, careca); rng = np.random.default_rng(semente); p, q = _raizes(H, couro(H, 0.46, -0.02, -0.70, careca), int(n * 1.25), rng, (0.60, 0.12, -0.62)); n = len(p); fr, la, ci = eixos(H); L_ = rng.uniform(*comp, (n, 1)); d = q * 0.55 - fr * 0.55 + ci * 0.12 + rng.normal(0, 0.18, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); pts = [p - q * 0.001]
    for i in range(5): d = d - q * 0.10 - ci * 0.05 + rng.normal(0, 0.06, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); pts.append(pts[-1] + d * L_ / 5)
    return fitas(np.stack(pts, 1), 0.00032, mat, rng, fr, nome, pai, 0.3)


def _cranio(H):
    """A cabeça como elipsoide: centro, eixos (frente, esquerda, cima) e raios."""
    V = (R_BASE @ H.skin().T).T; B = MH.base(); cab = V[np.array([i for i in MH.B_body_idx() if MH._cat(B["dom"][i]) == "head"])]; ax = np.stack(eixos(H), 1); loc = (cab - cab.mean(0)) @ ax; return cab.mean(0) + ax @ ((loc.max(0) + loc.min(0)) / 2), ax, (loc.max(0) - loc.min(0)) / 2


def preso(H, mat, pai=None, n=15000, semente=6, nome="cabelo_c", raio=0.040, alto=0.10, solto=260, cheio=1.0, mechas=0, fios=70):
    """Cabelo puxado para trás e preso num coque na nuca, com uns fios soltos no contorno do rosto.
    cheio = quanto ele arma em volta da cabeça (6 = penteado de 1920); mechas = quantas se soltaram e caem ao lado do rosto."""
    touca(H, mat, pai, 0.66, 0.20, -0.55); rng = np.random.default_rng(semente); p, q = _raizes(H, couro(H, 0.58, 0.10, -0.62), n, rng); ce, ax, ra = _cranio(H); m = 14; t = np.linspace(0, 1, m)[None, :, None]; e = (p - ce) @ ax / ra; l0 = np.linalg.norm(e, axis=1, keepdims=True); e = e / l0
    b = np.array([-0.93, 0.0, alto + 0.12]); b = b / np.linalg.norm(b); b = np.repeat(b[None], n, 0) + rng.normal(0, 0.05, (n, 3)); b /= np.linalg.norm(b, axis=1, keepdims=True); w = np.arccos(np.clip((e * b).sum(1), -0.98, 0.999))[:, None, None]
    P = (np.sin((1 - t) * w) * e[:, None] + np.sin(t * w) * b[:, None]) / np.sin(w); r = l0[:, None] * (1 - t) + 1.04 * t + (0.030 + 0.030 * rng.random((n, 1, 1)) ** (1 / max(cheio, 1))) * cheio * np.sin(np.pi * np.clip(t * 1.15, 0, 1)) ** (1 if cheio <= 1 else 0.7); P = ce + (P * r * ra) @ ax.T; P += rng.normal(0, 0.0011, (n, 1, 3)); o = fitas(P, 0.00042, mat, rng, None, nome, pai, 0.8)
    c = ce + ax @ (np.array([-0.93, 0, alto + 0.12]) * ra * 1.10) - ax[:, 0] * raio * 0.45; k = 1500; f = rng.uniform(0, 6.3, (k, 1)); th = f + np.linspace(0, 1, 18)[None] * rng.uniform(2.0, 4.5, (k, 1)); la = np.arccos(rng.uniform(-0.15, 1, (k, 1))) * 1.0; R_ = raio * rng.uniform(0.82, 1.06, (k, 1)); x = np.cos(la) * R_ * 0.85; y = np.sin(la) * R_ * np.cos(th); z = np.sin(la) * R_ * np.sin(th)
    fitas(c + np.stack([-x + 0 * th, y, z], -1) @ ax.T, 0.00040, mat, rng, None, nome, pai, 0.8)
    if solto:
        i = np.argsort(-(e[:, 0] + rng.normal(0, 0.10, n)))[:solto]; d = q[i] * 0.4 + ax[:, 0] * 0.15 + rng.normal(0, 0.35, (solto, 3)); s = [p[i]]; L_ = rng.uniform(0.03, 0.10, (solto, 1))
        for j in range(9): d = d - np.array([0, 0, 0.16]) + rng.normal(0, 0.12, (solto, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); s.append(s[-1] + d * L_ / 9)
        fitas(np.stack(s, 1), 0.00026, mat, rng, None, nome, pai, 0.3)
    if mechas: soltas(H, mat, p, e, ce, ax, ra, rng, mechas, nome, pai, fios=fios)
    return o


def soltas(H, mat, p, e, ce, ax, ra, rng, quantas, nome, pai, comp=(0.16, 0.30), fios=70):
    """Mechas que escaparam do penteado: nascem nas têmporas, passam por fora da bochecha e caem até o ombro."""
    m = 22; baixo = np.array([0, 0, -1.0]); tufos = []
    for k in range(quantas):
        lado = 1 if k % 2 else -1; alvo = np.array([rng.uniform(0.25, 0.62), lado * rng.uniform(0.66, 0.80), rng.uniform(0.20, 0.50)]); alvo /= np.linalg.norm(alvo); i0 = int(np.argmax(e @ alvo)); L_ = rng.uniform(*comp); fora = ax[:, 1] * lado; x = p[i0].copy(); d = fora * 0.8 + ax[:, 0] * 0.25; tr = [x.copy()]; f0, on = rng.uniform(0, 6.3), rng.uniform(0.004, 0.010)
        for j in range(m - 1):
            d = d * 0.72 + baixo * 0.42 + (fora * math.cos(f0 + j * 0.55) + ax[:, 0] * math.sin(f0 + j * 0.55)) * on * 12; d /= np.linalg.norm(d); x = x + d * L_ / (m - 1); q = (x - ce) @ ax / (ra * 1.07); r = np.linalg.norm(q)
            if r < 1: x = ce + (q / r * ra * 1.07) @ ax.T
            tr.append(x.copy())
        tr = np.array(tr); t = np.linspace(0, 1, m); a = rng.normal(0, 1, (fios, 1, 3)); fase = rng.uniform(0, 6.3, (fios, 1, 1)); ab = (0.0016 + 0.0042 * np.sin(np.pi * t) + 0.002 * t)[None, :, None]; tufos.append(tr[None] + a * ab + 0.0012 * np.sin(fase + t[None, :, None] * 9) * a[:, :, ::-1])
    return fitas(np.concatenate(tufos), 0.00030, mat, rng, None, nome, pai, 0.25)


def bigode(H, mat, pai=None, n=900, semente=8, nome="cabelo_b"):
    """Bigode cheio, caindo sobre o lábio de cima."""
    rng = np.random.default_rng(semente); B = MH.base(); V0 = H.V0; ez = np.mean([c for c, _ in _olhos0(H)], 0); k = H.k * 1.0; idx = {i for i in MH.B_body_idx() if MH._cat(B["dom"][i]) == "head"}; fr0 = max(V0[i][0] for i in idx)
    ok = {i for i in idx if abs(V0[i][1]) < 0.031 and -0.066 < V0[i][2] - ez[2] < -0.044 and V0[i][0] > fr0 - 0.045}; faces = [f for f in B["f"]["body"] if all(i in ok for i in f)]
    if not faces: raise SystemExit("bigode: não achei o lábio")
    p, q = _raizes(H, faces, n, rng); fr, la, ci = eixos(H); ce = p.mean(0); s = np.sign(((p - ce) @ la))[:, None]; d = q * 0.55 - ci * 0.75 + la * s * 0.55 + rng.normal(0, 0.12, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); L_ = rng.uniform(0.010, 0.020, (n, 1)); P = [p]
    for i in range(5): d = d - ci * 0.12 - q * 0.05; d /= np.linalg.norm(d, axis=1, keepdims=True); P.append(P[-1] + d * L_ / 5)
    return fitas(np.stack(P, 1), 0.00034, mat, rng, None, nome, pai, 0.4)


def crespo(H, mat, pai=None, n=1500, semente=3, nome="cachos", abre=0.042, raio=(0.0055, 0.0095)):
    """Permanente de senhora: cachos curtos e armados, cada um um fio enrolado."""
    touca(H, mat, pai, 0.64, 0.18, -0.58); rng = np.random.default_rng(semente); p, q = _raizes(H, couro(H, 0.55, 0.08, -0.65), n, rng); fr, la, ci = eixos(H); m = 15; t = np.linspace(0, 1, m)[None, :, None]; d = q + ci * 0.15 + rng.normal(0, 0.30, (n, 3)); d /= np.linalg.norm(d, axis=1, keepdims=True); a = np.cross(d, rng.normal(0, 1, (n, 3))); a /= np.linalg.norm(a, axis=1, keepdims=True); b = np.cross(d, a); L_ = rng.uniform(0.45, 1.0, (n, 1, 1)) * abre; R_ = rng.uniform(*raio, (n, 1, 1)); g = rng.uniform(7, 13, (n, 1, 1)); f0 = rng.uniform(0, 6.3, (n, 1, 1))
    P = p[:, None] + d[:, None] * L_ * t ** 0.8 + (a[:, None] * np.cos(g * t + f0) + b[:, None] * np.sin(g * t + f0)) * R_ * np.clip(t * 3, 0, 1) - ci * 0.010 * t ** 2; return fitas(feixe(P, rng, 7, 0.0030, 0.8, 0.0008, 0.9), 0.00030, mat, rng, fr, nome, pai, 0.5)
