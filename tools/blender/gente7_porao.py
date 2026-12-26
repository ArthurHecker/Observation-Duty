"""Figuras da rodada 7 para o porão (novas_porao.py): o sapo de boca costurada, o emparedado, os Lavadores guardados em pé e o velho Joaquim pescando no poço.
A frente delas é −Y na cena (+X no esqueleto)."""
FIGURAS = "por_sapo por_emparedado por_guardado por_pescador"
from mathutils.bvhtree import BVHTree
from gente import *
from gente import _braco_len, _camisola
from gente2 import roupa, _cats, _alisa_beira, _palma_no_vidro
from gente3 import _leva, _grito
from gente4 import sapatos
from gente5a import _rosto
from gente5b import _segura, _tomba_topo
from gente7_jardim import chapeu_palha, _morta, _cinza
import carne
import trajes as T_

TERNO = "male_elegantsuit01"


# ── o sapo ─────────────────────────────────────────────────────────
def _pele_sapo():
    m, nt, N, L, b = novo_mat("pele_sapo"); v = coord(nt, "Object"); tc = N.new("ShaderNodeTexCoord"); sp = N.new("ShaderNodeSeparateXYZ"); L.new(tc.outputs["Object"], sp.inputs[0])
    c = rampa(nt, ruido(nt, v, 9.0, 6, 0.62), 0.42, 0.58, (0.085, 0.072, 0.042), (0.245, 0.200, 0.115)); c = mistura(nt, c, (0.46, 0.40, 0.27), rampa(nt, sp.outputs["Z"], 0.095, 0.185, (0.80, 0.80, 0.80), (0, 0, 0)), "MIX"); c = mistura(nt, c, rampa(nt, ruido(nt, v, 38.0, 4, 0.6), 0.36, 0.56, (0.50, 0.45, 0.38), (1, 1, 1)), 0.75); L.new(c, b.inputs["Base Color"])
    b.inputs["Roughness"].default_value = 0.60; b.inputs["Specular IOR Level"].default_value = 0.25; bp = N.new("ShaderNodeBump"); bp.inputs["Strength"].default_value = 0.55; bp.inputs["Distance"].default_value = 0.004; L.new(ruido(nt, v, 120.0, 4, 0.6), bp.inputs["Height"]); L.new(bp.outputs["Normal"], b.inputs["Normal"]); return m


def _em_malha(o, pai):
    """Transforma um tubo em malha: a luz das figuras só chega em malha."""
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    if not me.materials: [me.materials.append(m) for m in o.data.materials]
    k = bpy.data.objects.new(o.name.split(".")[0] + "_m", me); bpy.context.scene.collection.objects.link(k); k.parent = pai; bpy.data.objects.remove(o, do_unlink=True); return k


def por_sapo(n=5):
    """Um sapo enorme (0,56 m de comprimento, 0,31 m de altura) sentado, de frente para −Y: a boca larga costurada de ponta a ponta com pontos grossos, os olhos cor de âmbar. v0 a v4: a papada enche."""
    g = vazio(nome="por_sapo"); t = liso("tmp_s", 0.5); ps = []

    def E(c, r, inc=0.0, rz=0.0): o = bola(1.0, *c, t, *r, seg=28); o.rotation_euler = (rad(inc), 0, rad(rz)); ps.append(o)

    def perna(pts):
        for (a, ra), (b, rb) in zip(pts, pts[1:]):
            for k in range(7): u = k / 6; ps.append(bola(ra + (rb - ra) * u, *(Vector(a).lerp(Vector(b), u)), t, seg=16))
    E((0, 0.060, 0.150), (0.178, 0.225, 0.130), -14); E((0, -0.085, 0.165), (0.150, 0.120, 0.118)); E((0, -0.185, 0.224), (0.150, 0.118, 0.074), -6); E((0, -0.200, 0.186), (0.144, 0.105, 0.056)); E((0, -0.175, 0.135), (0.108, 0.090, 0.056))
    for s in (-1, 1):
        E((s * 0.090, -0.196, 0.274), (0.043, 0.046, 0.038)); E((s * 0.122, -0.070, 0.250), (0.034, 0.072, 0.030), -8, s * 10); E((s * 0.105, 0.060, 0.115), (0.098, 0.150, 0.085)); E((s * 0.115, 0.150, 0.115), (0.075, 0.095, 0.085))
        perna((((s * 0.130, -0.100, 0.140), 0.048), ((s * 0.208, -0.070, 0.082), 0.036), ((s * 0.172, -0.205, 0.027), 0.023))); perna((((s * 0.120, 0.170, 0.100), 0.062), ((s * 0.238, 0.020, 0.112), 0.050), ((s * 0.218, 0.180, 0.034), 0.031), ((s * 0.262, 0.060, 0.018), 0.019)))
        for (x, y, z), dedos in (((0.172, -0.205, 0.017), ((-55, 0.056), (-18, 0.066), (18, 0.066), (52, 0.054))), ((0.262, 0.060, 0.015), ((-14, 0.060), (12, 0.092), (38, 0.082), (66, 0.052)))):
            for a, c in dedos: perna((((s * x, y, z), 0.0165), ((s * (x + math.sin(rad(a)) * c), y - math.cos(rad(a)) * c, 0.0125), 0.0125)))
    o = volume(ps, 0.007, "sapo", 4); me = o.data; P = np.array([tuple(v.co) for v in me.vertices]); Nn = np.array([tuple(v.normal) for v in me.vertices]); F = [tuple(f.vertices) for f in me.polygons]; rng = np.random.default_rng(7); longe = np.min([np.linalg.norm(P - (s * 0.098, -0.215, 0.282), axis=1) for s in (-1, 1)], 0)
    ok = np.flatnonzero((Nn[:, 2] > 0.02) & (P[:, 2] > 0.075) & (longe > 0.058) & ~((P[:, 1] < -0.215) & (P[:, 2] < 0.262))); rng.shuffle(ok); cs = []
    for i in ok:                                                                        # as verrugas, mais juntas nas costas
        r = rng.uniform(0.009, 0.019)
        if all(np.linalg.norm(P[i] - P[j]) > (r + q) * 1.05 for j, q in cs): cs.append((i, r))
        if len(cs) >= 190: break
    alto = np.zeros(len(P))
    for i, r in cs: alto += r * 0.46 * np.exp(-(np.linalg.norm(P - P[i], axis=1) / (r * 0.72)) ** 2)
    P = P + Nn * alto[:, None]; sm = lambda t: (lambda k: k * k * (3 - 2 * k))(np.clip(t, 0, 1)); papo = np.exp(-(np.linalg.norm((P - (0, -0.235, 0.130)) / (0.105, 0.085, 0.062), axis=1)) ** 2) * sm((0.182 - P[:, 2]) / 0.030) * (P[:, 1] < 0); flanco = np.exp(-(((np.abs(P[:, 0]) - 0.17) / 0.07) ** 2 + ((P[:, 1] - 0.07) / 0.13) ** 2 + ((P[:, 2] - 0.13) / 0.07) ** 2)); pele = _pele_sapo(); escuro = liso("boca_sapo", (0.012, 0.010, 0.008), 0.7); li = liso("linha_sapo", (0.74, 0.68, 0.55), 0.75); amb = liso("olho_sapo", (0.86, 0.56, 0.13), 0.07, brilho=0.9); pr = liso("pupila_sapo", (0.004, 0.004, 0.004), 0.06, brilho=0.9)
    zb = lambda a: 0.206 - 0.021 * (a / 100) ** 2 + 0.013 * (abs(a) / 100) ** 6
    for i in range(n):
        k = math.sin(math.pi / 2 * i / (n - 1)); Q = P + Nn * (papo * 0.050 * k - flanco * 0.012 * k)[:, None]; v = vazio(nome=f"v{i}", pai=g); m2 = me.copy(); m2.vertices.foreach_set("co", Q.astype(np.float32).ravel()); m2.polygons.foreach_set("use_smooth", [True] * len(F)); m2.materials.clear(); m2.materials.append(pele); m2.update(); c = bpy.data.objects.new("sapo_c", m2); bpy.context.scene.collection.objects.link(c); c.parent = v; s_ = c.modifiers.new("sub", "SUBSURF"); s_.levels = s_.render_levels = 1; bv = BVHTree.FromPolygons([tuple(q) for q in Q], F)

        def pt(a, z, sai=0.0):                                                          # o ponto da pele na direção a (graus a partir do focinho), na altura z
            d = Vector((math.sin(rad(a)), -math.cos(rad(a)), 0)); r = bv.ray_cast(Vector((0, -0.165, z)) + d * 0.5, -d); return r[0] + (r[1] if r[1].dot(d) > 0 else -r[1]) * sai
        _em_malha(tubo([tuple(pt(a, zb(a), 0.0008)) for a in np.linspace(-102, 102, 35)], 0.0050, escuro, None, "boca", res=3), v)
        for j in range(-6, 7):
            a = j * 14.5; w = 1.6 * (-1) ** j; A_, B_ = pt(a - w, zb(a) + 0.024, 0.002), pt(a + w, zb(a) - 0.023, 0.002); _em_malha(tubo([tuple(A_ - (pt(a - w, zb(a) + 0.024, 0.008) - A_)), tuple(A_ + (pt(a, zb(a) + 0.016, 0.006) - A_) * 0.4), tuple(pt(a, zb(a), 0.0085)), tuple(B_ + (pt(a, zb(a) - 0.016, 0.006) - B_) * 0.4), tuple(B_ - (pt(a + w, zb(a) - 0.023, 0.008) - B_))], 0.0043, li, None, "ponto_s", res=3), v); [bola(0.0062, *q, escuro, pai=v, seg=8) for q in (A_, B_)]
        f0 = pt(87 + 1.6, zb(87) - 0.023, 0.004); _em_malha(tubo([tuple(f0), tuple(f0 + Vector((0.012, -0.004, -0.018))), tuple(f0 + Vector((0.016, -0.010, -0.050))), tuple(f0 + Vector((0.010, -0.014, -0.082)))], 0.0036, li, None, "ponta_s", res=3), v)
        for s in (-1, 1): d = Vector((s * 0.52, -0.82, 0.24)).normalized(); e = vazio(s * 0.099, -0.222, 0.285, 0, "olho_e", v); e.rotation_mode = "QUATERNION"; e.rotation_quaternion = d.to_track_quat("-Y", "Z"); bola(0.034, 0, 0, 0, amb, pai=e, seg=32); bola(1.0, 0, -0.0310, 0, pr, 0.0175, 0.0060, 0.0078, e, seg=24)
        if i: esconde(v)
    bpy.data.objects.remove(o, do_unlink=True); return g


# ── o emparedado ───────────────────────────────────────────────────
def por_emparedado():
    """Só o que sai da parede: o rosto, de olhos abertos, e as duas mãos espalmadas para a frente. Origem no meio dos olhos; a parede passa 0,045 m atrás dele. Punhos (do corpo): esquerdo +0,27 de lado e −0,12 de altura; direito −0,255 e −0,33."""
    g = vazio(nome="por_emparedado"); H = Corpo(dict(age=46, male=1.0, muscle=0.35, weight=0.28, height=0.5), 1.76); mira(H, (1, 0.10, 0.10), 4); _grito(H, 10, 1.1); arregala(H, 1.6); r = _rosto(H)["meio"]; _leva(H, -float(r[0]), -float(r[1]), -float(r[2]))
    _palma_no_vidro(H, "L", np.array([-0.012, 0.270, -0.120]), 9, -9, (-1.0, 0.4, -0.7)); _palma_no_vidro(H, "R", np.array([-0.012, -0.255, -0.330]), 9, 12, (-1.0, 0.4, -0.7)); H.dedos("R", 0.20); H.dedos("L", 0.10)
    sem = {i for i, c in _cats().items() if c not in ("head", "neck", "larm", "hand")}; corpo_malha(H, pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6, 0.6), g, sem=sem); olhos(H, g, 0.0, jeito="viva", fundo=0.10, para=(1, 0.18, 0.15)); print("EMPAREDADO dedos", [round(float(x), 3) for l in ("L", "R") for x in H.joint(f"finger3-3.{l}", "tail")]); return g


# ── os guardados ───────────────────────────────────────────────────
def por_guardado():
    """Um Lavador guardado em pé: duro, os braços caídos ao lado do corpo, a cabeça baixa, a máscara de boca costurada. Três alturas (v0 1,80 · v1 1,69 · v2 1,87). Origem entre os pés."""
    g = vazio(nome="por_guardado"); ce = camisola_mat("lona_lavador", (0.225, 0.225, 0.215), 0.85); ms = camisola_mat("mascara_lav", (0.50, 0.485, 0.44), 0.45); ln = liso("linha_m", (0.018, 0.016, 0.015), 0.7); lu = liso("luva_l", (0.045, 0.045, 0.045), 0.5, brilho=0.5)
    for i, (alt, gordo, baixa, lado, abre) in enumerate(((1.80, 0.42, 41, 5, 0.030), (1.69, 0.52, 47, -9, 0.035), (1.87, 0.34, 37, 8, 0.025))):
        v = vazio(nome=f"v{i}", pai=g); H = Corpo(dict(age=45, male=1.0, muscle=0.45, weight=gordo, height=0.6), alt); junta_pes(H, 0.17); [H.gira(o, (0, 1, 0), a) for o, a in (("spine02", 6), ("neck01", baixa * 0.45), ("head", baixa * 0.35))]
        for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.02, s * abre, -0.985 * _braco_len(H, l)]), (-1.0, 0.25, 0)); H.dedos(l, 0.12)
        H.assenta(); c = corpo_malha(H, pele_mat()); cam = _camisola(H, 0.035, 0.5, 1.04, 20, c, massa=0.3, pregas=0.03); hd = H.junta("head"); om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; q = hd + Vector((0, 0.0, 0.10))
        cz = volume([funil((0, 0), [(om.z - 0.30, 0.288, 0.225, om.x, om.y - 0.01), (om.z - 0.16, 0.280, 0.208, om.x, om.y - 0.005), (om.z - 0.03, 0.255, 0.180, om.x, om.y), (om.z + 0.045, 0.180, 0.148, om.x, (om.y + q.y) / 2), (q.z - 0.115, 0.126, 0.140, q.x, q.y + 0.01), (q.z + 0.01, 0.136, 0.158, q.x, q.y + 0.014), (q.z + 0.10, 0.116, 0.150, q.x, q.y + 0.034), (q.z + 0.160, 0.045, 0.085, q.x, q.y + 0.070)], 64, sobe=4, pregas=0.012)], 0.0125, "capuz", 4)
        recorta(cz, lambda p, n: (p.y < q.y - 0.045 and ((p.x - q.x) / 0.098) ** 2 + ((p.z - (q.z - 0.010)) / 0.145) ** 2 < 1) or (n.z < -0.6 and p.z < om.z - 0.24)); _alisa_beira(cz, 24); pv = Vector((q.x, q.y + 0.045, q.z - 0.13)); _tomba_topo(cz, pv, baixa * 0.85, lado, om.z + 0.02, q.z - 0.06); veste(cam, ce, 0.004, 1, v); veste(cz, ce, 0.007, 1, v)
        cab = vazio(*pv, 0, "cab_lav", v); cab.rotation_euler = (rad(baixa * 0.85), 0, rad(lado)); d = q - pv; bola(0.1, d.x, d.y + 0.034, d.z + 0.058, ce, 1.0, 1.32, 0.95, cab).name = "manto_alto"

        def rosto(u, w, sai=0.0):
            a = (u - 0.5) * 2.5; b = (w - 0.5) * 2.45; x = math.sin(a) * math.cos(b) * 0.094; z = math.sin(b) * 0.150; y = -math.cos(a) * math.cos(b) * 0.112; nz = 0.017 * math.exp(-((x / 0.017) ** 2 + ((z + 0.012) / 0.035) ** 2)); ob = 0.012 * sum(math.exp(-(((x - s * 0.034) / 0.02) ** 2 + ((z - 0.026) / 0.017) ** 2)) for s in (-1, 1)); return (d.x + x, d.y - 0.018 + y - nz + ob - sai, d.z - 0.012 + z)
        grade("mascara", 40, 44, rosto, ms, cab, 0.003); vb = 0.5 + math.asin(-0.066 / 0.150) / 2.45; ub = lambda x: 0.5 + math.asin(max(-1, min(1, x / (0.094 * math.cos((vb - 0.5) * 2.45))))) / 2.5; tubo([rosto(ub(-0.043 + 0.086 * k / 12), vb + 0.006 * math.sin(k * 1.1), 0.003) for k in range(13)], 0.0040, ln, cab)
        for k in range(9): x = -0.040 + 0.010 * k; tubo([rosto(ub(x - 0.002), vb + 0.050, 0.003), rosto(ub(x), vb, 0.006), rosto(ub(x + 0.002), vb - 0.050, 0.003)], 0.0028, ln, cab, res=3)
        yo, yc = (abs(float(H.J[H.bones[b]["head"]][1])) for b in ("upperarm01.L", "lowerarm01.L")); roupa(H, "mangas", ("uarm", "larm"), ce, 0.030, 0.020, 0.08, v, lambda k: abs(H.V0[k][1]) > yo + 0.45 * (yc - yo), 0); roupa(H, "luva", ("hand",), lu, 0.006, 0, 0.1, v, None, 1); roupa(H, "bota", ("foot",), lu, 0.012, 0, 0.1, v, None, 0); bpy.data.objects.remove(c, do_unlink=True)
        if i: esconde(v)
    return g


# ── o pescador ─────────────────────────────────────────────────────
def por_pescador():
    """Joaquim Faria (1920) sentado na beira do poço, as pernas para dentro, de terno de linho e chapéu de palha, a vara de bambu nas duas mãos. Origem no assento. v0 a v5: a vara e a linha, que envergam quando alguma coisa puxa."""
    g = vazio(nome="por_pescador"); b = vazio(nome="corpo_pe", pai=g); H = Corpo(dict(age=63, male=1.0, muscle=0.22, weight=0.12, height=0.75), 1.78); senta(H, 80, 76, 9); [H.gira(o, (0, 1, 0), a) for o, a in (("spine05", 5), ("spine03", 5), ("spine02", 4))]; assento(H, 0.006)
    e = np.array([0.62, 0.05, 0.78]); e /= np.linalg.norm(e); f = (0.78, 0.0, -0.62); A = np.array([0.23, -0.10, 0.27])
    for l, p, s in (("R", A, 1), ("L", A + e * 0.23, -1)): _segura(H, l, R_BASE @ p, f, (0.0, s, 0.0), 0.92, (-0.5, 0.8, -0.8))
    mira(H, (0.80, 0.0, -0.26), 4); arregala(H, 1.0); corpo_malha(H, _morta(), b, sem=T_.por_baixo(TERNO)); olhos(H, b, 0.0, jeito="ela", fundo=0.24); cs = T_.traje(H, TERNO, b, amassa=0.010); sapatos(H, b); mt = _cinza(0.40); carne.curto(H, mt, b, 6000, careca=0.25); carne.bigode(H, mt, b, 1000); chapeu_palha(H, b, 8); bam = liso("bambu", (0.60, 0.49, 0.30), 0.45, brilho=0.45); fio = liso("linha_pesca", (0.80, 0.78, 0.72), 0.5)
    for o, mt_ in zip(cs, (pano("linho_j", (0.47, 0.45, 0.40), 0.5, 140, 0.35), pano("linho_c", (0.085, 0.080, 0.075), 0.5, 140, 0.40))): o.data.materials.clear(); o.data.materials.append(mt_)      # a foto do terno é preta: aqui o paletó é de linho claro e a calça é escura, para a roupa se ler de longe
    for i, k in enumerate((0.10, 0.28, 0.14, 0.80, 1.0, 0.50)):
        v = vazio(nome=f"v{i}", pai=g); pts = []
        for j in range(18): s = -0.26 + 1.36 * j / 17; u = max(0.0, (s - 0.25) / 0.85); pts.append(tuple(R_BASE @ (A + e * s + np.array([0.05 * k * u * u, 0, -0.42 * k * u ** 2.2]))))
        o = tubo(pts, 0.0120, bam, v, "vara", res=5); t = pts[-1]; tubo([t, (t[0], t[1], t[2] - 0.4), (t[0], t[1], 0.0), (t[0], t[1], -0.57)], 0.0042, fio, v, "linha_p", res=3)
        for j, p in enumerate(o.data.splines[0].points): p.radius = 1 - 0.70 * j / 17
        if i: esconde(v)
    print("PESCADOR joelho", [round(float(x), 3) for x in H.joint("lowerleg01.L")], "pe", [round(float(x), 3) for x in H.joint("foot.L", "tail")]); return g
