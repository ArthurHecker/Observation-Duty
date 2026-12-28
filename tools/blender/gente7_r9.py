"""Rodada 9: figuras novas e as que entraram no lugar de outras."""
from gente3 import *
from gente3 import _malha_grupo, _camisola, _gola, _grito
from gente2 import _dedos_beira, _alisa_beira, _braco_len, _cats
from gente5a import _rosto
from carne import dentes
from gente5b import _tomba_topo
FIGURAS = "inquilina lavador_boca"


def inquilina():
    """Mulher de camisola pendurada pelas mãos (ou pedindo colo): os braços compridos demais para cima, o cabelo na frente do rosto. Origem nas mãos (z = 0), o corpo para baixo, frente −Y.
    v0 a cabeça caída · v1 a cabeça de lado · v2 o queixo erguido, um olho no meio do cabelo."""
    g = vazio(nome="inquilina"); pl = pele_mat("pele_cal", (0.68, 0.65, 0.61), 0.6)
    for i, (ombro, baixa, tomba, abre) in enumerate(((-0.86, 40, 6, 17), (-0.82, 26, 24, 20), (-0.80, 2, 14, 23))):
        H = Corpo(dict(age=44, male=0.0, muscle=0.12, weight=0.10, height=0.62), 1.72); [H.alongar(f"{o}.{l}", f) for l in LADOS for o, f in (("upperarm01", 1.28), ("upperarm02", 1.28), ("lowerarm01", 1.36), ("lowerarm02", 1.36))]; [H.alongar(o, 1.2) for o in ("neck01", "neck02")]; H.dedos_longos(1.4); junta_pes(H, 0.13); [H.gira("foot." + l, (0, 1, 0), 38) for l in LADOS]
        S = (H.joint("upperarm01.L") + H.joint("upperarm01.R")) / 2; T = np.eye(4); T[2, 3] = ombro - S[2]; T[0, 3] = -S[0]
        for b in H.M: H.M[b] = T @ H.M[b]
        H._dirty = True
        for l, s in (("L", 1), ("R", -1)):
            y = s * (0.16 + 0.86 * math.tan(rad(abre)) * 0.5); H.braco(l, np.array([0.06, y, 0.0]), (-0.5, s * 0.8, 0.2)); H.dedos(l, 0.55 if i < 2 else 0.30)
        for o, k in (("neck01", 0.4), ("neck02", 0.3), ("head", 0.3)): H.gira(o, (0, 1, 0), baixa * k); H.gira(o, (1, 0, 0), tomba * k)
        v = vazio(nome=f"v{i}", pai=g); c = corpo_malha(H, pl, v); olhos(H, v, 6.0); pe = min(H.junta("foot." + l).z for l in LADOS)
        cam = _camisola(H, pe + 0.26, 0.30, 0.85, 26, c, massa=0.22); veste(cam, camisola_mat("camisola_velha", (0.34, 0.32, 0.285), 0.9), 0.003, 1, v)
        cabelo(H, cabelo_mat("molhado", (0.020, 0.018, 0.017)), 620, (0.34, 0.66), 0.0085, 24, True, 7 + i, v, (), queda=0.95, volume_=0.006); print("INQUILINA", i, flush=True)
        if i: esconde(v)
    return g


def lavador_boca():
    """Um Lavador em pé, de frente, os braços largados e o rosto erguido para quem filma lá de cima. A máscara é pano colado na cara dele, e a costura da boca arrebentou.
    v0 a boca começa a abrir, com os pontos ainda segurando · v1 aberta, metade dos fios no ar · v2 o queixo passa do que dá. Origem nos pés, frente −Y."""
    g = vazio(nome="lavador_boca"); ce = camisola_mat("lona_lavador", (0.225, 0.225, 0.215), 0.85); ms = camisola_mat("mascara_lav", (0.50, 0.485, 0.44), 0.45); ln = liso("linha_m", (0.018, 0.016, 0.015), 0.7); pl = pele_mat("pele_defunto", (0.60, 0.57, 0.54), 0.55, 0.45); lu = liso("luva_l", (0.045, 0.045, 0.045), 0.7)
    for i, (abre, estica, sobe, desce) in enumerate(((15, 1.12, 27, 0.0), (31, 1.45, 30, 0.020), (45, 1.95, 33, 0.048))):
        H = Corpo(dict(age=45, male=1.0, muscle=0.45, weight=0.45, height=0.6), 1.84); junta_pes(H, 0.18); H.gira("spine02", (0, 1, 0), 5)
        for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.07, s * 0.13, -0.97 * _braco_len(H, l)]), (-1.0, s * 0.35, 0)); H.dedos(l, 0.42)
        H.assenta(); om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; q = H.junta("head") + Vector((0, 0.0, 0.10)); v = vazio(nome=f"v{i}", pai=g)
        if not i:                                                                      # a capa, as luvas e as botas são as mesmas nas três
            c = corpo_malha(H, pl); cam = _camisola(H, 0.035, 0.5, 1.25, 22, c, massa=0.3, pregas=0.03); veste(cam, ce, 0.004, 0, g); roupa(H, "luva", ("hand",), lu, 0.006, 0, 0.1, g, None, 1); roupa(H, "bota", ("foot",), lu, 0.012, 0, 0.1, g, None, 0); bpy.data.objects.remove(c, do_unlink=True)
        cz = funil((0, 0), [(om.z - 0.30, 0.345, 0.245, om.x, om.y - 0.01), (om.z - 0.16, 0.330, 0.222, om.x, om.y - 0.005), (om.z - 0.03, 0.288, 0.188, om.x, om.y), (om.z + 0.045, 0.190, 0.150, om.x, (om.y + q.y) / 2), (q.z - 0.115, 0.130, 0.146, q.x, q.y + 0.01), (q.z + 0.01, 0.138, 0.160, q.x, q.y + 0.014), (q.z + 0.10, 0.118, 0.152, q.x, q.y + 0.034), (q.z + 0.160, 0.045, 0.085, q.x, q.y + 0.070)], 64, sobe=4, pregas=0.012); cz = volume([cz], 0.0125, "capuz", 4)
        recorta(cz, lambda p, n: (p.y < q.y - 0.040 and ((p.x - q.x) / 0.100) ** 2 + ((p.z - (q.z - 0.012 - desce)) / (0.148 + desce)) ** 2 < 1) or (n.z < -0.6 and p.z < om.z - 0.24)); _alisa_beira(cz, 24); pv = Vector((q.x, q.y + 0.045, q.z - 0.13)); _tomba_topo(cz, pv, -sobe, 0, om.z + 0.02, q.z - 0.06); veste(cz, ce, 0.007, 1, v)
        cab = vazio(*pv, 0, "cab_lav", v); cab.rotation_euler = (rad(-sobe), 0, 0); d = q - pv; bola(0.1, d.x, d.y + 0.036, d.z + 0.056, ce, 1.0, 1.32, 0.95, cab).name = "manto_alto"
        for o, k in (("neck01", 0.24), ("neck02", 0.30), ("head", 0.46)): H.gira(o, (0, 1, 0), -sobe * k)
        _grito(H, abre, estica); ca = _cats(); _malha_grupo(H, ["body"], "rosto", pl, lambda k: ca.get(k) in ("head", "neck"), pai=v); dentes(H, v, (0.66, 0.59, 0.46))
        mk = roupa(H, "mascara", ("head", "neck"), ms, 0.0065, 0.0012, 0.05, v, None, 1); mk.modifiers["lis"].iterations = 4
        E = _rosto(H)["eixos"]; a, b = H.joint("oris05", "tail"), H.joint("oris01", "tail"); m = (a + b) / 2; hh = abs(float((a - b) @ E[:, 2])) / 2 + (0.011, 0.014, 0.016)[i]; hw = (0.030, 0.036, 0.040)[i]; loc = lambda p: E.T @ (R_BASE.T @ np.array(p) - m); mundo_ = lambda d_: tuple(R_BASE @ (m + E @ np.array(d_)))
        def rasga(p, n):
            f, y, z = loc(p); t = math.atan2(z / hh, y / hw); return f > -0.085 and math.hypot(y / hw, z / hh) < 1 + 0.10 * math.sin(5 * t + 1.7 * i) + 0.07 * math.sin(11 * t + i)
        recorta(mk, rasga); viz = {}
        for f in mk.data.polygons:
            for k in f.edge_keys: viz[k] = viz.get(k, 0) + 1
        B = np.array([loc(mk.data.vertices[j].co) for j in {j for k, n in viz.items() if n == 1 for j in k}]); B = B[(np.abs(B[:, 1]) < hw * 1.5) & (np.abs(B[:, 2]) < hh * 1.5)]; rnd = random.Random(31 + i); print("BOCA", i, "beira", len(B), "meia altura %.3f" % hh, flush=True)
        for k in range(9):                                                             # os pontos da costura: os que seguram atravessam a boca, os outros caem da beira
            y = (k - 4) / 4 * hw * 0.86; ci = min((x for x in B if x[2] > 0), key=lambda x: abs(x[1] - y)); bx = min((x for x in B if x[2] < 0), key=lambda x: abs(x[1] - y - rnd.uniform(-0.004, 0.004))); fr = np.array([0.0045, 0, 0])
            for ponta, s in ((ci, 1), (bx, -1)): tubo([mundo_(ponta + fr + np.array([-0.002, 0, 0.012 * s])), mundo_(ponta + fr + np.array([0.0015, 0, 0.005 * s])), mundo_(ponta + fr)], 0.0019, ln, v, res=3)      # o resto do ponto, preso no pano
            if k in ((0, 1, 2, 4, 5, 7, 8), (0, 1, 7, 8), (0,))[i]: tubo([mundo_(ci + fr), mundo_((ci + bx) / 2 + np.array([0.006, rnd.uniform(-0.002, 0.002), 0])), mundo_(bx + fr)], 0.0017, ln, v, res=3); continue
            for ponta, c_ in ((ci, rnd.uniform(0.022, 0.052)), (bx, rnd.uniform(0.012, 0.030))):
                P0 = np.array(mundo_(ponta + fr)); fo = np.array(R_BASE @ E[:, 0]); la = rnd.uniform(-0.012, 0.012); tubo([tuple(P0), tuple(P0 + fo * 0.008 + np.array([la * 0.3, 0, -0.10 * c_])), tuple(P0 + fo * 0.010 + np.array([la * 0.7, 0, -0.55 * c_])), tuple(P0 + fo * 0.007 + np.array([la, 0, -c_]))], 0.0017, ln, v, res=4)
        if i: esconde(v)
    return g
