"""Elenco de apoio: vulto, agachado, a que rasteja, enlutados, bandidos, crachá azul, vigia e os Lavadores (estes viram GLB)."""
import copy
from gente import *
from gente import _malha_grupo, _braco_len, _camisola, _vestido_sentado, _alonga_ela
import trajes as T_

HOMEM = dict(age=42, male=1.0, muscle=0.45, weight=0.5, height=0.55)


def _cats():
    B = MH.base(); return {i: ("head" if B["dom"][i].startswith(("oculi", "orbic", "brow", "cheek", "nose", "lip")) else MH._cat(B["dom"][i])) for i in MH.B_body_idx()}


def roupa(H, nome, partes, mat, folga=0.02, rugas=0.012, esc=0.10, pai=None, filtro=None, sub=1, cinto=None):
    """Roupa justa: a própria pele das regiões pedidas, afastada, alisada e amarrotada.
    cinto = altura (no corpo em pé) da barra: a peça é cortada reta ali, e não no contorno das faces."""
    c = _cats(); ok = {i for i in c if c[i] in partes and (filtro is None or filtro(i))}
    if filtro is None or cinto is not None:                                           # duas voltas a mais: cobre a emenda
        for _ in range(2): ok = ok | {i for f in MH.base()["f"]["body"] if any(k in ok for k in f) for i in f}
    if cinto is not None: ok = {i for i in ok if H.V0[i][2] > cinto - 0.09}
    o = _malha_grupo(H, ["body"], nome, mat, lambda i: i in ok, folga, pai)
    if cinto is not None: _barra(o, H, ok, cinto)
    s = o.modifiers.new("lis", "SMOOTH"); s.iterations = 8; s.factor = 0.5
    if sub: o.modifiers.new("sub", "SUBSURF").render_levels = sub; o.modifiers["sub"].levels = sub
    if rugas: t = bpy.data.textures.new("rug_" + nome, "CLOUDS"); t.noise_scale = esc; t.noise_depth = 3; d = o.modifiers.new("rug", "DISPLACE"); d.texture = t; d.strength = rugas * 2; d.mid_level = 0.45
    e = o.modifiers.new("esp", "SOLIDIFY"); e.thickness = 0.004; e.offset = 0; return o


def _barra(o, H, ok, z):
    """Corta a peça na altura z do corpo em repouso, dividindo as arestas que cruzam a barra."""
    V = R_BASE @ H.skin().T; ids = sorted(ok); from mathutils.kdtree import KDTree; k = KDTree(len(ids)); [k.insert(Vector(V[:, i]), n) for n, i in enumerate(ids)]; k.balance(); bm = bmesh.new(); bm.from_mesh(o.data); lay = bm.verts.layers.float.new("rz")
    for v in bm.verts: v[lay] = float(H.V0[ids[k.find(v.co)[1]]][2]) - z
    for e in [e for e in bm.edges if (e.verts[0][lay] > 1e-5) != (e.verts[1][lay] > 1e-5)]: a, b = e.verts; t = a[lay] / (a[lay] - b[lay]); n = bmesh.utils.edge_split(e, a, min(0.98, max(0.02, t)))[1]; n[lay] = 0.0
    for f in list(bm.faces):
        q = [v for v in f.verts if abs(v[lay]) < 1e-9]
        if len(q) == 2 and min(v[lay] for v in f.verts) < 0 < max(v[lay] for v in f.verts):
            try: bmesh.utils.face_split(f, q[0], q[1])
            except ValueError: pass
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if min(v[lay] for v in f.verts) < -1e-9 and max(v[lay] for v in f.verts) < 1e-6 or sum(v[lay] for v in f.verts) < -1e-6 and max(v[lay] for v in f.verts) <= 1e-9], context="FACES")
    [bm.verts.remove(v) for v in [v for v in bm.verts if not v.link_faces]]; bm.verts.layers.float.remove(lay); bm.to_mesh(o.data); bm.free(); o.data.update()


def cabelo_curto(H, cor=(0.03, 0.025, 0.02), pai=None, folga=0.010, careca=0.0):
    """Cabelo curto de homem, fio a fio. O fundo escuro fica por baixo dos fios (carne.touca), e não na linha da testa."""
    carne.curto(H, cabelo_mat("cab_curto%.2f" % cor[0], cor, 0.45), pai, careca=careca)


def bracos_baixos(H, abre=0.10, frente=0.03, k=0.97):
    for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); T = _braco_len(H, l); H.braco(l, S + np.array([frente, s * abre, -k * T]), (-1.0, 0.25, 0)); H.dedos(l, 0.35)


def _breu(): return liso("sombra_viva", 0.0022, 1.0, brilho=0.0)


# ── vulto, agachado, rasteja ───────────────────────────────────────
def vulto():
    """Alguém parado no escuro: homem alto e magro demais, braços compridos, sobretudo aberto na frente, descalço. A luz da câmera não pega nele: sobra o contorno de gente, um fio de brilho no rosto e nas mãos, e os olhos claros, olhando por baixo da testa."""
    H = Corpo(dict(age=66, male=1.0, muscle=0.10, weight=0.06, height=0.8), 1.92); g = vazio(nome="vulto"); H.cava = 0.85
    for o, f in (("upperarm01", 1.10), ("upperarm02", 1.10), ("lowerarm01", 1.14), ("lowerarm02", 1.14), ("lowerleg01", 1.05), ("upperleg01", 1.05)): [H.alongar(f"{o}.{l}", f) for l in LADOS]
    H.dedos_longos(1.3); junta_pes(H, 0.15); bracos_baixos(H, 0.12); H.gira("spine02", (0, 1, 0), 7); mira(H, (0.96, 0.0, -0.20), 8); H.assenta(); v = vazio(nome="v0", pai=g)
    pl = pele_mat("pele_vulto", (0.03, 0.03, 0.03), 0.5); so = liso("breu_pano", (0.0068, 0.0068, 0.0072), 0.60, brilho=0.28); c = corpo_malha(H, pl); aba_casaco(H, v, so, 0.30, c, rodada=0.60); bpy.data.objects.remove(c, do_unlink=True)
    corpo_malha(H, pl, v, sem=T_.por_baixo("male_elegantsuit01")); T_.traje(H, "male_elegantsuit01", v, cima=(0.01, 0.01, 0.01), baixo=(0.01, 0.01, 0.01), suja=0, amassa=0.006, solta=0.006); cinto(H, v, so, H.junta("spine05").z + 0.03, 0.040, 0.050); pe = liso("breu_pele", (0.0085, 0.0080, 0.0076), 0.40, brilho=0.42)
    for o in filhos(v):
        if o.type == "MESH": o.data.materials.clear(); o.data.materials.append(pe if o.name.startswith("corpo") else so)
    olhos(H, v, 0.0, jeito="morta", fundo=0.24, para=(0.93, 0.0, 0.36)); carne.curto(H, cabelo_mat("cab_vulto", (0.006, 0.006, 0.006), 0.3), v, n=6000, comp=(0.03, 0.075), careca=0.22); return g


def agachado():
    H = Corpo(dict(age=72, male=0.8, muscle=0.1, weight=0.05, height=0.6), 1.76); g = vazio(nome="agachado"); [H.alongar(f"{o}.{l}", 1.16) for l in LADOS for o in ("upperarm01", "upperarm02", "lowerarm01", "lowerarm02")]; H.dedos_longos(1.3)
    senta(H, 118, 142, 9); H.gira("spine05", (0, 1, 0), 17); H.gira("spine03", (0, 1, 0), 15); H.gira("spine01", (0, 1, 0), 13); H.gira("neck01", (0, 1, 0), 14)
    hd = H.joint("head")
    for l, s in (("L", 1), ("R", -1)): H.braco(l, hd + np.array([0.15, s * 0.055, -0.03 - 0.05 * (s > 0)]), (0.1, s * 0.9, -0.6)); H.dedos(l, 0.7)
    H.assenta(); pl = pele_mat("pele_morta", (0.50, 0.46, 0.43), 0.6)
    for i, vira in enumerate((0, 104, 166)):                                        # v2: a cabeça vira toda para trás, sem o corpo se mexer
        h = copy.deepcopy(H); v = vazio(nome=f"v{i}", pai=g)
        for j, q in ((("neck02", 0.4), ("head", 0.6)) if vira < 120 else (("neck01", 0.2), ("neck02", 0.25), ("neck03", 0.25), ("head", 0.3))) if vira else (): h.gira(j, (0, 0, 1), vira * q)
        if vira > 120: h.gira("head", (0, 1, 0), 62)                                    # e o queixo sobe: o rosto encontra a câmera, lá no alto
        corpo_malha(h, pl, v, sem=T_.por_baixo("male_casualsuit05")); olhos(h, v, 9.0); T_.traje(h, "male_casualsuit05", v, cima=(0.42, 0.39, 0.33), baixo=(0.075, 0.070, 0.065), suja=0.75)
        if i: esconde(v)
    return g


def rasteja():
    """De quatro, comprida demais, de cabeça para baixo: mãos e pés no teto (z = 0), o corpo pendurado para baixo."""
    g = vazio(nome="rasteja")
    for i, s0 in enumerate((1, -1)):
        H = Corpo(VELHA, 1.70); _alonga_ela(H); H.gira("root", (0, 1, 0), 84)
        for l, s in (("L", 1), ("R", -1)):
            a = s * s0; H.gira("upperleg01." + l, (0, 1, 0), -62 - 26 * a); H.gira("upperleg01." + l, (0, 0, 1), -s * 34); H.gira("lowerleg01." + l, (0, 1, 0), 74 + 20 * a); H.gira("foot." + l, (0, 1, 0), -30)
        z0 = min(H.joint("foot." + l)[2] for l in LADOS)
        for l, s in (("L", 1), ("R", -1)): S = H.joint("upperarm01." + l); H.braco(l, np.array([S[0] + 0.42 - 0.30 * s * s0, S[1] + s * 0.34, z0]), (-0.4, s * 0.8, 1.0)); H.dedos(l, 0.1)
        H.gira("neck01", (0, 1, 0), -26); H.gira("neck02", (0, 1, 0), -24); H.gira("head", (1, 0, 0), 24)
        V = H.skin()[MH.B_body_idx()]; T = np.eye(4); T[1, 1] = T[2, 2] = -1; T[2, 3] = V[:, 2].min(); T[0, 3] = -float(V[:, 0].mean())
        for b in H.M: H.M[b] = T @ H.M[b]
        H._dirty = True; v = vazio(nome=f"v{i}", pai=g); from gente3 import _camisola_pose, _sob_pano; c = corpo_malha(H, pele_mat()); r = _camisola_pose(H, c, 0.80, 1.30, punhos=True); bpy.data.objects.remove(c, do_unlink=True); veste(r, camisola_mat("trapo_m", (0.70, 0.67, 0.60), 0.7), 0.003, 1, v); corpo_malha(H, pele_mat(), v, sem=_sob_pano(H, 0.26)); olhos(H, v, 9.0)
        cabelo(H, cabelo_mat("grisalho", (0.17, 0.165, 0.155)), 1300, (0.45, 0.7), 0.0042, 24, False, 5, v, (), queda=0.9, volume_=0.01)
        if i: esconde(v)
    return g


def mao():
    """Antebraço e mão compridos demais, saindo rentes ao chão. Ponta dos dedos para −Y, punho na origem."""
    H = Corpo(VELHA, 1.72); H.alongar("lowerarm01.L", 1.5); H.alongar("lowerarm02.L", 1.5); H.dedos_longos(1.6); S = H.joint("upperarm01.L"); T = _braco_len(H, "L"); H.braco("L", S + np.array([0.985 * T, 0.0, 0.0]), (0, 0.6, 0.8)); H.dedos("L", 0.12); c = _cats(); lado = lambda i: H.V0[i][1] > 0
    g = vazio(nome="mao"); o = _malha_grupo(H, ["body"], "mao_m", pele_mat(), lambda i: c.get(i) in ("larm", "hand") and lado(i), 0, g); w = H.junta("wrist.L"); co = np.array([v.co for v in o.data.vertices]); mn = co[:, 2].min()
    o.location = (-w.x, -w.y, 0.004 - mn); o.modifiers.new("sub", "SUBSURF").render_levels = 1; return g


def _dedos_beira(H, l, solta=0.0):
    """Dedos passando por cima de uma beira: quase retos na primeira junta, dobrados na segunda, a ponta encostando na parede."""
    for f, k in ((2, 0.92), (3, 1.0), (4, 1.03), (5, 0.96)):
        for seg, ang in ((1, 0.62 + solta), (2, 0.86), (3, 0.30)): bn = f"finger{f}-{seg}.{l}"; n = H._palm(l); d = H.joint(bn, "tail") - H.joint(bn); H.rotate(bn, MH._rot(np.cross(d, n), ang * k))


def inquilino():
    """A coisa do poço, subindo. Origem no centro da boca (z = 0 na beira; a pedra vai de 0,47 a 0,62 m), frente −Y.
    v0 só as mãos na beira · v1 o alto da cabeça · v2 a cabeça mais alta, com os cotovelos acima dela."""
    g = vazio(nome="inquilino"); pl = pele_mat("pele_poco", (0.52, 0.49, 0.45), 0.7, 0.28)
    for i, (ombro, baixa, tomba, abre) in enumerate(((-0.55, 44, 8, 34), (-0.36, 40, 14, 35), (-0.17, 22, 26, 38))):
        H = Corpo(dict(age=80, male=0.5, muscle=0.05, weight=0.0, height=0.6), 1.86); [H.alongar(f"{o}.{l}", f) for l in LADOS for o, f in (("upperarm01", 1.55), ("upperarm02", 1.55), ("lowerarm01", 1.62), ("lowerarm02", 1.62))]; [H.alongar(o, 1.4) for o in ("neck01", "neck02")]; H.dedos_longos(1.8)
        H.gira("spine02", (0, 1, 0), 14); S = (H.joint("upperarm01.L") + H.joint("upperarm01.R")) / 2; T = np.eye(4); T[2, 3] = ombro - S[2]; T[0, 3] = -0.10 - S[0]
        for b in H.M: H.M[b] = T @ H.M[b]
        H._dirty = True
        for l, s in (("L", 1), ("R", -1)):
            a = rad(abre + 4 * s); H.braco(l, np.array([0.535 * math.cos(a), s * 0.535 * math.sin(a), 0.062]), (-0.25, 0.70, 1.0))
            t = np.array([math.cos(a * 0.75), s * math.sin(a * 0.75), -0.08]); t = t / np.linalg.norm(t); w = "wrist." + l; H.rotate(w, MH._between(H.joint("finger3-1." + l) - H.joint(w), t))
            n = H._palm(l); al = np.array([0, 0, -1.0]); al = al - t * (al @ t); H.rotate(w, MH._rot(t, math.atan2(np.cross(n, al) @ t, n @ al))); _dedos_beira(H, l, 0.07 * s)      # palma na pedra, dedos caindo para fora da beira
        for o, k in (("neck01", 0.4), ("neck02", 0.3), ("head", 0.3)): H.gira(o, (0, 1, 0), baixa * k); H.gira(o, (1, 0, 0), tomba * k)
        v = vazio(nome=f"v{i}", pai=g); corpo_malha(H, pl, v); olhos(H, v, 9.0); roupa(H, "trapo_i", ("torso", "hips", "uleg"), pano("trapo_i", (0.045, 0.043, 0.040), 0.6, 60, 0.5), 0.016, 0.012, 0.06, v); cabelo(H, cabelo_mat("molhado", (0.020, 0.018, 0.017)), 560, (0.30, 0.62), 0.0085, 24, True, 7, v, (), queda=0.95, volume_=0.006)
        if i: esconde(v)
    return g


# ── velório ────────────────────────────────────────────────────────
def _veu(H, mat, pai, comp=0.78, abre=62):
    """Mantilha preta caindo da cabeça até os cotovelos, aberta na frente."""
    c = H.junta("head") + Vector((0, 0.01, 0.10)); o = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; lo = abs(H.junta("upperarm01.L").x - H.junta("upperarm01.R").x) / 2 + 0.075; rnd = random.Random(4); fa = [rnd.uniform(0, 6) for _ in range(3)]

    def f(u, v):
        a = rad(-90 + abre + u * (360 - 2 * abre)); s = v * comp
        if v < 0.22: t = v / 0.22; r = 0.128 * math.sin(t * math.pi / 2); return (c.x + math.cos(a) * r, c.y + math.sin(a) * r * 1.1, c.z + 0.125 * math.cos(t * math.pi / 2) - 0.0)
        t = (v - 0.22) / 0.78; e = min(1, t / 0.32); e = e * e * (3 - 2 * e); rx, ry = 0.128 + (lo - 0.128) * e, 0.14 + 0.05 * e; z = c.z - t * comp * 0.92; k = 1 + (0.03 + 0.09 * t) * math.sin(a * 9 + fa[0]) * 0.8 + 0.05 * t * math.sin(a * 5 + fa[1]); cy = c.y + (o.y - c.y) * e
        return (c.x + (o.x - c.x) * e + math.cos(a) * rx * k, cy + math.sin(a) * ry * k + 0.02 * t, z)
    return grade("veu", 90, 40, f, mat, pai, 0.003)


def enlutada():
    H = Corpo(dict(age=66, male=0.0, muscle=0.3, weight=0.5, height=0.5), 1.60); g = vazio(nome="enlutada"); junta_pes(H, 0.16)
    for l, s in (("L", 1), ("R", -1)): r = H.joint("root"); H.braco(l, np.array([r[0] + 0.20, s * 0.03, r[2] + 0.12]), (-0.6, s * 0.9, -0.4)); H.dedos(l, 0.6)
    H.assenta(); c = corpo_malha(H, pele_mat("pele_luto", (0.52, 0.47, 0.43), 0.25)); pr = pano("crepe_v", (0.026, 0.025, 0.026), 0.35, 80, 0.2); cam = _camisola(H, 0.07, 0.96, 1.0, 20, c, massa=0.25, pregas=0.022); veste(cam, pr, 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True); vm = pano("mantilha", (0.018, 0.017, 0.018), 0.6, 60, 0.1)
    for i, (baixa, tomba) in enumerate(((20, 0), (34, 6), (10, -16))):
        h = copy.deepcopy(H); h.gira("neck01", (0, 1, 0), baixa * 0.5); h.gira("head", (0, 1, 0), baixa * 0.5); h.gira("neck02", (1, 0, 0), tomba); v = vazio(nome=f"v{i}", pai=g); corpo_malha(h, pele_mat("pele_luto", (0.52, 0.47, 0.43), 0.25), v); olhos(h, v, 9.0); roupa(h, "gola", ("neck", "torso", "uarm"), pr, 0.010, 0.004, 0.05, v); cabelo_curto(h, (0.13, 0.125, 0.12), v, 0.012); _veu(h, vm, v, 0.74 + 0.1 * i, 46)
        if i: esconde(v)
    return g


# ── homens ─────────────────────────────────────────────────────────
def _homem_vestido(h, v, camisa, calca, sapato, cab=(0.03, 0.025, 0.02), pele=None, manga=("uarm", "larm"), careca=0.0, folga=0.02):
    """camisa e calca são só a cor do pano: a peça é a roupa de foto (trajes.py). "jaqueta" no nome = a jaqueta de brim por cima da camisa; o resto = camisa de manga comprida."""
    nome = "male_casualsuit05" if camisa.name.startswith(("jaqueta", "moletom", "capa")) else "male_casualsuit01"; cor = lambda m: tuple(m.get("cor", (0.2, 0.2, 0.2)))
    corpo_malha(h, pele or pele_mat("pele_homem", (0.42, 0.33, 0.27), 0.15), v, sem=T_.por_baixo(nome)); olhos(h, v, 7.0); ro = T_.traje(h, nome, v, cima=cor(camisa), baixo=cor(calca)); tenis(h, v, sapato, liso("sola_p", (0.010, 0.009, 0.008), 0.6))
    if cab: cabelo_curto(h, cab, v, careca=careca)
    return ro


def _tira_pele(v, some):
    """Tira da malha do corpo as faces desses pontos (a metade da frente do pé, que fica dentro do sapato: os dedos furavam a ponta)."""
    for o in filhos(v):
        if o.type != "MESH" or "pontos" not in o or len(o["pontos"]) != len(o.data.vertices): continue
        q = [int(k) in some for k in o["pontos"]]
        if not any(q): continue
        bm = bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); fs = [f for f in bm.faces if all(q[w.index] for w in f.verts)]; bmesh.ops.delete(bm, geom=fs, context="FACES_ONLY"); bm.to_mesh(o.data); bm.free(); o.data.update()


def tenis(H, v, pr=None, so=None, pes=("L", "R")):
    """Tênis de verdade, de sola clara, na forma e na direção do pé: a pele pintada de preto mostrava os dedos."""
    c = _cats(); V = (R_BASE @ H.skin().T).T; pe = np.array([i for i in c if c[i] == "foot"]); lado = H.V0[pe][:, 1]; pr, so = pr or liso("tenis", (0.03, 0.03, 0.03), 0.6), so or liso("sola_t", (0.36, 0.35, 0.32), 0.7)
    for l, s in (("L", 1), ("R", -1)):
        if l not in pes: continue
        Q = V[pe[lado * s > 0]]; a = np.array(H.junta("foot." + l)); lat = np.array(H.junta("toe1-1." + l) - H.junta("toe5-1." + l)); lat /= np.linalg.norm(lat); d = np.array(H.junta("toe3-1." + l)) - a; d -= lat * d.dot(lat); d /= np.linalg.norm(d); up = np.cross(d, lat)
        if l == "L": up = -up                                                              # pela anatomia (o dedão fica do lado de dentro): com o pé esticado, medir pelo joelho punha a sola em cima
        if up.dot(np.array(H.junta("lowerleg01." + l)) - a) < 0: print("TÊNIS a sola ficava virada", v.name, l, flush=True)
        ang = min(np.radians(np.linspace(-45, 45, 37)), key=lambda t: np.ptp(Q @ (up * math.cos(t) + d * math.sin(t)))); d, up = d * math.cos(ang) - up * math.sin(ang), up * math.cos(ang) + d * math.sin(ang)          # o pé é mais fino na direção que sai da sola
        x, y, z = Q @ d, Q @ lat, Q @ up; x0, x1, z0 = x.min() - 0.014, x.max() + 0.016, z.min() - 0.012; NL, NC = 16, 22; T = np.linspace(0, 1, NL); _tira_pele(v, set(pe[lado * s > 0][x > x0 + 0.45 * (x1 - x0)].tolist()))
        faixa = [np.abs((x - x0) / (x1 - x0) - t) < 0.09 for t in T]; meio = lambda f, r: np.array([f(r[q]) if q.any() else np.nan for q in faixa]); cheio = lambda r: np.convolve(np.pad(np.interp(T, T[~np.isnan(r)], r[~np.isnan(r)]), 2, mode="edge"), np.ones(5) / 5, "valid")
        yc, yl, zt = cheio(meio(lambda r: (r.min() + r.max()) / 2, y)), cheio(meio(lambda r: np.ptp(r) / 2, y)) + 0.010, np.minimum(cheio(meio(np.max, z)) - z0 + 0.012, 0.125); ponta = np.sqrt(np.clip(1 - (2 * T - 1) ** 8, 0, 1)) * 0.94 + 0.06; rd = lambda q, e: math.copysign(abs(q) ** e, q)
        for nome, m, larg, base_, topo in (("cano", pr, 1.0, np.full(NL, 0.016), zt), ("sola", so, 1.07, np.zeros(NL), np.full(NL, 0.026))):
            vs, fs = [], []
            for i, t in enumerate(T):
                h = (topo[i] - base_[i]) / 2 * (ponta[i] if nome == "cano" else 1)
                for j in range(NC): k = 2 * math.pi * j / NC; vs.append(tuple(d * (x0 + (x1 - x0) * (0.5 + (t - 0.5) * (1.02 if nome == "sola" else 1))) + lat * (yc[i] + yl[i] * larg * ponta[i] * rd(math.cos(k), 0.62)) + up * (z0 + base_[i] + h + h * rd(math.sin(k), 0.62 if nome == "cano" else 0.25))))
            for i in range(NL - 1): fs += [(i * NC + j, i * NC + (j + 1) % NC, (i + 1) * NC + (j + 1) % NC, (i + 1) * NC + j) for j in range(NC)]
            fs += [tuple(reversed(range(NC))), tuple((NL - 1) * NC + j for j in range(NC))]; o = malha(nome + "_tenis", vs, fs, m, True, v); o.modifiers.new("sub", "SUBSURF").render_levels = 1


def traje(H, v, i=0, pele=None, mochila=False, em_pe=True):
    """Quem entra para roubar: jaqueta escura e calça clara, ou camisa clara e calça escura. No mesmo cinza, de longe a roupa sumia e o ladrão parecia nu."""
    k = i % 2; peca = ("male_casualsuit05", "male_casualsuit01")[k]
    corpo_malha(H, pele or pele_mat("pele_homem", (0.42, 0.33, 0.27), 0.15), v, sem=T_.por_baixo(peca)); olhos(H, v, 7.0)          # embaixo da roupa não há pele: ela furava a calça
    T_.traje(H, peca, v, cima=((0.040, 0.041, 0.046), (0.27, 0.26, 0.245))[k], baixo=((0.21, 0.21, 0.215), (0.040, 0.042, 0.050))[k], suja=0.5); tenis(H, v)
    if not mochila: return
    a, b = H.junta("upperarm01.L"), H.junta("upperarm01.R"); u = (H.junta("neck01") - H.junta("spine04")).normalized(); l = (a - b).normalized(); f = l.cross(u).normalized(); u = f.cross(l).normalized(); m = (a + b) / 2                    # u = para cima, l = para a esquerda dele, f = para a frente
    g = vazio(nome="mochila", pai=v); g.matrix_world = Matrix((( l.x, -f.x, u.x, 0), (l.y, -f.y, u.y, 0), (l.z, -f.z, u.z, 0), (0, 0, 0, 1))); g.location = m - u * 0.44 - f * 0.255; lo = pano("lona_m", (0.075, 0.070, 0.060), 0.6, 70, 0.4); fe = liso("fivela", (0.42, 0.41, 0.38), 0.35, metal=0.6)
    for q in (caixa(0.31, 0.17, 0.43, 0, 0, 0, lo, 0.050, pai=g), caixa(0.29, 0.19, 0.13, 0, 0.004, 0.325, lo, 0.045, pai=g), caixa(0.24, 0.07, 0.19, 0, 0.105, 0.045, lo, 0.028, pai=g)):
        t = bpy.data.textures.new("rug_moch", "CLOUDS"); t.noise_scale = 0.09; q.modifiers.new("sub", "SUBSURF").render_levels = 2; d = q.modifiers.new("rug", "DISPLACE"); d.texture = t; d.strength = 0.022; d.mid_level = 0.5
    for s in (-1, 1): caixa(0.022, 0.012, 0.07, s * 0.075, 0.105, 0.265, fe, 0.003, pai=g)
    for o, s in ((a, 1), (b, -1)):
        e = m + (o - m) * 0.62; tubo([tuple(p) for p in (e - f * 0.17 + u * 0.02, e - f * 0.09 + u * 0.135, e + f * 0.05 + u * 0.150, e + f * 0.165 + u * 0.03, e + f * 0.185 - u * 0.13, e + f * 0.09 + l * s * 0.06 - u * 0.27, e - f * 0.14 + l * s * 0.03 - u * 0.33)], 0.017, lo, v)


def bandido():
    g = vazio(nome="bandido"); sa = liso("tenis", (0.03, 0.03, 0.03), 0.6)
    for i in range(2):
        H = Corpo(dict(age=27, male=1.0, muscle=0.5 + 0.2 * i, weight=0.35 + 0.3 * i, height=0.5 + 0.2 * i), 1.74 + 0.08 * i); s0 = 1 if i == 0 else -1; H.gira("spine05", (0, 1, 0), 7); H.gira("spine02", (0, 1, 0), 8)
        for l, s in (("L", 1), ("R", -1)): H.gira("upperleg01." + l, (0, 1, 0), -17 * s * s0); H.gira("lowerleg01." + l, (0, 1, 0), 16 if s * s0 < 0 else 9); H.gira("upperleg01." + l, (1, 0, 0), s * 4)
        S, T = H.joint("upperarm01.L"), H.joint("upperarm01.R"); H.braco("L", S + np.array([0.40, -0.04, -0.22]), (-0.2, 0.9, -0.8)); H.braco("R", T + (np.array([0.12, -0.10, -0.46]) if i == 0 else np.array([0.28, 0.02, -0.34])), (-0.8, -0.5, -0.2)); [H.dedos(l, 0.95) for l in LADOS]
        H.gira("neck01", (0, 1, 0), 8); H.gira("head", (0, 0, 1), 24 * s0); H.assenta(); v = vazio(nome=f"v{i}", pai=g); traje(H, v, i, mochila=i == 1)
        B = MH.base(); V0 = H.V0; ez = np.mean([V0[sorted({k for f in B["f"][q] for k in f})].mean(0) for q in ("helper-l-eye", "helper-r-eye")], 0); ok = lambda k, V0=V0, ez=ez: not (abs(V0[k][2] - ez[2]) < 0.018 and V0[k][0] > ez[0] - 0.045)
        roupa(H, "touca", ("head", "neck"), liso("touca", (0.012, 0.012, 0.013), 0.95, brilho=0.05), 0.010, 0.004, 0.03, v, ok, 1); roupa(H, "luva", ("hand",), sa, 0.006, 0, 0.1, v)
        m = H.junta("wrist.L"); tubo([tuple(m + Vector((0.02, -0.02, -0.02))), tuple(m + Vector((0.03, -0.22, -0.03)))], 0.02, M("breu"), v); q = m + Vector((0.032, -0.235, -0.032)); b = bola(0.026, q.x, q.y, q.z, luz_mat("lanterna_b", 26, (1, 1, 0.95)), pai=v, seg=14); b.lightgroup = "out"; b.visible_shadow = False
        if i: esconde(v)
    return g


def _palma_no_vidro(H, l, ponto, abre=6.0, giro=0.0, polo=(-0.25, 0.75, -1.0)):
    """Punho no ponto, dedos para cima e a palma para a frente (+X do esqueleto): a mão de quem encosta num vidro. abre = leque dos dedos; giro = inclinação da mão."""
    s = 1 if l == "L" else -1; w = "wrist." + l; H.braco(l, ponto, polo); W = H.joint(w)
    H.rotate(w, MH._between(H.joint("finger3-1." + l) - W, (0, 0, 1))); n = H._palm(l); H.rotate(w, MH._rot((0, 0, 1), -math.atan2(n[1], n[0]))); H.gira(w, (1, 0, 0), giro); H.dedos(l, 0.05)
    for d, k in ((2, 1.3), (3, 0.35), (4, -0.5), (5, -1.5)): H.gira(f"finger{d}-1.{l}", (1, 0, 0), s * k * abre)


def bandido_vidro():
    """Um deles de volta, colado no vidro da guarita: inclinado, a palma esquerda aberta no vidro e a outra mão no queixo. Fica quase no escuro: o rosto e a mão de perto vêm de uma foto (tools/arte/guarita.py)."""
    H = Corpo(dict(age=27, male=1.0, muscle=0.65, weight=0.5, height=0.6), 1.78); g = vazio(nome="bandido_vidro"); junta_pes(H, 0.24); H.gira("spine05", (0, 1, 0), 11); H.gira("spine02", (0, 1, 0), 9); H.gira("neck01", (0, 1, 0), -8); H.gira("head", (0, 1, 0), -8); H.assenta()
    q = H.joint("head"); _palma_no_vidro(H, "L", np.array([q[0] + 0.15, q[1] + 0.165, q[2] - 0.035]), 6.0, -6); H.braco("R", np.array([q[0] + 0.10, q[1] - 0.075, q[2] - 0.13]), (-0.2, 0.7, -1.0)); H.dedos("R", 0.6)
    pr = pano("moletom", (0.035, 0.036, 0.04), 0.5, 80, 0.3); je = pano("jeans_b", (0.055, 0.06, 0.075), 0.5, 70, 0.4); sa = liso("tenis", (0.03, 0.03, 0.03), 0.6); v = vazio(nome="v0", pai=g); _homem_vestido(H, v, pr, je, sa, None, folga=0.036)
    B = MH.base(); V0 = H.V0; ez = np.mean([V0[sorted({k for f in B["f"][q] for k in f})].mean(0) for q in ("helper-l-eye", "helper-r-eye")], 0)
    roupa(H, "touca", ("head",), pano("la", (0.016, 0.016, 0.018), 0.6, 160, 0.4), 0.012, 0.006, 0.03, v, lambda k: V0[k][2] > ez[2] + 0.035, 1); roupa(H, "gola", ("neck",), pr, 0.026, 0.012, 0.05, v); return g


def arrastado():
    """Um dos homens, de bruços, puxado pelos pés: braços esticados e unhas no chão, a cabeça erguida para quem olha. Com rz = 180 os pés apontam para o fundo do Corredor. Vai em tempo real."""
    H = Corpo(dict(age=27, male=1.0, muscle=0.5, weight=0.35, height=0.5), 1.74); g = vazio(nome="arrastado"); H.gira("root", (0, 1, 0), 88)
    for l, s, k in (("L", 1, 17), ("R", -1, 9)): H.gira("upperleg01." + l, (0, 1, 0), k); H.gira("upperleg01." + l, (0, 0, 1), s * 5); H.gira("foot." + l, (0, 1, 0), 38)
    z0 = float(H.skin()[MH.B_body_idx()][:, 2].min())
    for l, s, x in (("L", 1, 0.50), ("R", -1, 0.36)): S = H.joint("upperarm01." + l); H.braco(l, np.array([S[0] + x, S[1] + s * 0.13, z0 + 0.055]), (-0.3, s * 0.9, 0.5)); H.dedos(l, 0.5)
    H.gira("neck01", (0, 1, 0), -26); H.gira("neck02", (0, 1, 0), -20); H.gira("head", (0, 1, 0), -22); H.gira("head", (1, 0, 0), 9); H.assenta()
    pr = pano("capa", (0.09, 0.088, 0.085), 0.5, 80, 0.3); je = pano("jeans_b", (0.055, 0.06, 0.075), 0.5, 70, 0.4); sa = liso("tenis", (0.03, 0.03, 0.03), 0.6); v = vazio(nome="v0", pai=g); _homem_vestido(H, v, pr, je, sa, None, folga=0.032); return g


CORES_ARRASTADO = dict(capa_cor=0.17, cores={"pele_homem": 0.40, "jeans_b": 0.11, "tenis": 0.30}, pesos={"pele_homem": 0.30, "jeans_b": 0.22, "tenis": 0.08})


def cracha_azul():
    """De costas, parado, no meio da Sala. Na segunda pose a cabeça está virada para trás demais."""
    H = Corpo(HOMEM, 1.78); g = vazio(nome="cracha_azul"); junta_pes(H, 0.16); bracos_baixos(H, 0.09, 0.02, 0.985); H.assenta(); br, ca, sa = pano("camisa_b", (0.60, 0.59, 0.56), 0.3, 120, 0.15), pano("calca_s", (0.045, 0.045, 0.05), 0.3, 90, 0.2), liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6)
    for i, vira in enumerate((0, 158)):
        h = copy.deepcopy(H)
        if vira: [h.gira(o, (0, 0, 1), vira * k) for o, k in (("neck01", 0.22), ("neck02", 0.27), ("neck03", 0.22), ("head", 0.29))]; h.gira("head", (1, 0, 0), 10)
        v = vazio(nome=f"v{i}", pai=g); _homem_vestido(h, v, br, ca, sa, pele=pele_mat("pele_cr", (0.50, 0.44, 0.40), 0.3), folga=0.0275); q = h.junta("spine02"); caixa(0.075, 0.006, 0.105, q.x, q.y - 0.17, q.z - 0.10, liso("azul", (0.03, 0.06, 0.32), 0.4), 0.004, pai=v)
        if i: esconde(v)
    return g


def vigia():
    """Você, de costas, na cadeira da guarita. v0 você; v1 inclinado; v2 o outro, de costas; v3 o outro com a cabeça virada para a câmera."""
    g = vazio(nome="vigia"); un, ca, sa = pano("jaqueta", (0.060, 0.062, 0.068), 0.35, 110, 0.25), pano("calca_v", (0.05, 0.052, 0.06), 0.3, 90, 0.2), liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6)
    for i in range(4):
        voce = i < 2; H = Corpo(HOMEM if voce else dict(age=80, male=0.6, muscle=0.05, weight=0.05, height=0.8), 1.76 if voce else 1.98); senta(H, 84, 84, 8); H.gira("spine05", (0, 1, 0), 6 + 9 * (i == 1)); H.gira("spine02", (0, 1, 0), 9 + 6 * (i == 1))
        if i == 1: H.gira("neck02", (1, 0, 0), 16)
        if not voce: H.alongar("neck02", 1.3); H.alongar("neck03", 1.25)
        assento(H, 0.48); r = H.joint("root")
        for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([r[0] + (0.46 if voce else 0.30), s * (0.20 if voce else 0.30), r[2] + (0.24 if voce else -0.30)]), (-0.5, s * 0.8, -0.6)); H.dedos(l, 0.4)
        if i == 2: H.gira("neck02", (1, 0, 0), 26); H.gira("head", (1, 0, 0), 14)
        if i == 3: [H.gira(o, (0, 0, 1), -158 * k) for o, k in (("spine01", 0.10), ("neck01", 0.20), ("neck02", 0.24), ("neck03", 0.20), ("head", 0.26))]; H.gira("head", (1, 0, 0), 14)          # a volta repartida por mais juntas: em três só, o pescoço afinava
        v = vazio(nome=f"v{i}", pai=g); _homem_vestido(H, v, un if voce else pano("trapo_o", (0.42, 0.40, 0.35), 0.4, 90, 0.6), ca, sa, (0.03, 0.025, 0.02) if voce else None, pele=None if voce else pele_mat("pele_morta", (0.50, 0.46, 0.43), 0.6), folga=0.030 if voce else 0.02)
        if i: esconde(v)
    return g


def vigia_casa():
    """Final: você em casa, na cadeira de balanço, mãos nas coxas, olhando para baixo. v1 = levantou os olhos para a câmera."""
    from gente5b import _mao
    g = vazio(nome="vigia_casa"); cz, ca, sa = pano("camiseta_v", (0.34, 0.335, 0.32), 0.3, 110, 0.2), pano("calca_v", (0.05, 0.052, 0.06), 0.3, 90, 0.2), liso("chinelo", (0.05, 0.04, 0.03), 0.7)
    for i in range(2):
        H = Corpo(HOMEM, 1.76); senta(H, 84, 80, 9); H.gira("spine05", (0, 1, 0), -4); H.gira("spine02", (0, 1, 0), 12); assento(H, 0.44)
        for l, s in (("L", 1), ("R", -1)): q = H.joint("lowerleg01." + l); r = H.joint("root"); H.braco(l, r + (q - r) * 0.62 * np.array([1, 0, 1]) + np.array([0, q[1] - r[1], 0.128]), (-0.6, s * 0.8, -0.35)); _mao(H, l, (0.97, -s * 0.12, -0.10), (0.0, 0.0, -1.0), 0.20)      # a palma pousa em cima da calça
        H.gira("neck01", (0, 1, 0), 22 if i == 0 else -4); H.gira("head", (0, 1, 0), 20 if i == 0 else -16)
        if i: H.gira("head", (0, 0, 1), 34)
        v = vazio(nome=f"v{i}", pai=g); _homem_vestido(H, v, cz, ca, sa, (0.03, 0.025, 0.02), manga=("uarm",), folga=0.022)
        if i: esconde(v)
    return g


def costas():
    """Os vigias de antes, sentados, para as fotos do porão tiradas de trás. v0 Rosa, v1 Olavo (os mesmos corpos e roupas de gente4.py), v2 Jair."""
    import gente4 as G4
    g = vazio(nome="costas"); jair = dict(age=34, male=1.0, muscle=0.5, weight=0.4, height=0.6)
    for i, alt in enumerate((1.60, 1.70, 1.80)):
        H = Corpo((G4.ROSA, G4.OLAVO, jair)[i], alt); senta(H, 84, 82, 6); H.gira("spine05", (0, 1, 0), (4, 8, 12)[i]); H.gira("spine02", (0, 1, 0), (10, 10, 12)[i]); assento(H, 0.45)
        for l, s in (("L", 1), ("R", -1)): q = H.joint("lowerleg01." + l); r = H.joint("root"); H.braco(l, np.array([r[0] + (q[0] - r[0]) * 0.55, s * 0.09, q[2] + 0.11]), (-0.6, s * 0.9, -0.35)); H.dedos(l, 0.5)
        baixa = lambda h, i=i: (h.gira("neck01", (0, 1, 0), (16, 10, 14)[i]), h.gira("neck02", (1, 0, 0), (0, 7, -5)[i])); v = vazio(nome=f"v{i}", pai=g)
        if i == 0: G4.veste_rosa(H, g, v, baixa, True, pele="pele_retrato", boca=0)
        elif i == 1: baixa(H); G4.veste_olavo(H, g, v, pele="pele_retrato")
        else: baixa(H); _homem_vestido(H, v, pano("jaqueta", (0.060, 0.062, 0.068), 0.35, 110, 0.25), pano("calca_v", (0.05, 0.052, 0.06), 0.3, 90, 0.2), liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6), (0.05, 0.032, 0.02), folga=0.032)
        if i: esconde(v)
    return g


def fita(pts, larg, mat, pai=None):
    """Tira de pano passando pelos pontos."""
    P = [Vector(p) for p in pts]; vs, fs = [], []
    for i, p in enumerate(P):
        d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); l = d.cross(Vector((0, 1, 0))).normalized() * larg / 2; vs += [tuple(p - l), tuple(p + l)]
        if i: k = 2 * i; fs.append((k - 2, k - 1, k + 1, k))
    me = bpy.data.meshes.new("fita"); me.from_pydata(vs, [], fs); o = bpy.data.objects.new("fita", me); bpy.context.scene.collection.objects.link(o); me.materials.append(mat); o.parent = pai; s = o.modifiers.new("e", "SOLIDIFY"); s.thickness = 0.006; return o


def bandido_muro():
    """v0 montado na grade do muro (origem no topo do muro, frente para o lado do corpo); v1 já caiu no jardim, agachado."""
    g = vazio(nome="bandido_muro"); sa = liso("tenis", (0.03, 0.03, 0.03), 0.6)
    for i in range(2):
        H = Corpo(dict(age=27, male=1.0, muscle=0.5 + 0.2 * i, weight=0.35 + 0.3 * i, height=0.5 + 0.2 * i), 1.74 + 0.08 * i); v = vazio(nome=f"v{i}", pai=g)
        if i == 0:
            junta_pes(H, 0.27); H.gira("spine05", (0, 1, 0), 14); H.gira("spine02", (0, 1, 0), 16); H.assenta(); r = H.joint("root"); T = H.joint("upperarm01.R"); H.braco("L", np.array([r[0] + 0.33, 0.02, r[2] - 0.02]), (-0.7, 0.8, 0.1)); H.braco("R", T + np.array([0.24, -0.36, -0.16]), (-0.4, -0.7, -0.6)); H.gira("neck01", (0, 0, 1), -22); H.gira("head", (0, 0, 1), -46); H.gira("head", (0, 1, 0), 12); lan = "R"
        else:
            senta(H, 104, 132, 14); H.gira("spine05", (0, 1, 0), 20); H.gira("spine02", (0, 1, 0), 14); H.gira("neck01", (0, 1, 0), -22); H.gira("head", (0, 1, 0), -14); H.assenta(); S, T = H.joint("upperarm01.L"), H.joint("upperarm01.R"); H.braco("L", S + np.array([0.42, 0.04, -0.20]), (-0.2, 0.9, -0.7)); H.braco("R", np.array([T[0] + 0.16, T[1] - 0.14, 0.07]), (-0.6, -0.8, 0.0)); lan = "L"
        [H.dedos(l, 0.95) for l in LADOS]; traje(H, v, i, mochila=i == 1)
        B = MH.base(); V0 = H.V0; ez = np.mean([V0[sorted({k for f in B["f"][q] for k in f})].mean(0) for q in ("helper-l-eye", "helper-r-eye")], 0); ok = lambda k, V0=V0, ez=ez: not (abs(V0[k][2] - ez[2]) < 0.018 and V0[k][0] > ez[0] - 0.045)
        roupa(H, "touca", ("head", "neck"), liso("touca", (0.012, 0.012, 0.013), 0.95, brilho=0.05), 0.010, 0.004, 0.03, v, ok, 1); roupa(H, "luva", ("hand",), sa, 0.006, 0, 0.1, v); m = H.junta("wrist." + lan); d = Vector((0.03, -0.20, -0.05)) if i else Vector((-0.20, -0.09, -0.09)); d = d.normalized()
        tubo([tuple(m + d * 0.02), tuple(m + d * 0.23)], 0.02, M("breu"), v); q = m + d * 0.245; b = bola(0.026, q.x, q.y, q.z, luz_mat("lanterna_b", 26, (1, 1, 0.95)), pai=v, seg=14); b.lightgroup = "out"; b.visible_shadow = False; g[f"lan{i}"] = [*q, *d]
        if i: esconde(v)
    return g


def _topo(H):
    """Alto da cabeça: (centro, altura)."""
    V = (R_BASE @ H.skin()[MH.B_body_idx()].T).T; z = V[:, 2].max(); q = V[V[:, 2] > z - 0.09]; return Vector(((q[:, 0].min() + q[:, 0].max()) / 2, (q[:, 1].min() + q[:, 1].max()) / 2, z))


def chapeu(x, y, z, rz=0, pai=None, inclina=0):
    g = vazio(x, y, z, rz, "chapeu", pai); g.rotation_euler[0] = rad(inclina); f = pano("feltro", (0.10, 0.085, 0.07), 0.5, 120, 0.3); torno([(0.175, 0.006), (0.185, 0.0), (0.165, -0.004), (0.095, 0.004), (0.097, 0.03), (0.092, 0.085), (0.070, 0.118), (0.030, 0.108), (0.001, 0.100)], 0, 0, 0, f, 30, g).scale = (0.90, 1.08, 1); torno([(0.0985, 0.008), (0.0985, 0.034), (0.096, 0.036)], 0, 0, 0, liso("fita_ch", (0.02, 0.018, 0.016), 0.5), 30, g).scale = (0.90, 1.08, 1); return g


def aba_casaco(H, v, mat, barra, corpo_o, rodada=0.55, massa=0.42, abre=0.10, quadros=22):
    """A parte de baixo de um casaco comprido: pano de verdade que cai da cintura e se abre na frente, com o cinto por cima da emenda. O resto do casaco é o paletó de foto."""
    so = _camisola(H, barra, 0.5, rodada, quadros, corpo_o, massa=massa, pregas=0.016, franzido=0.0); z = H.junta("spine05").z + 0.035; q = H.junta("root")
    recorta(so, lambda p, n: p.z > z or (p.y < q.y and abs(p.x - q.x) < 0.010 + max(0.0, q.z + 0.04 - p.z) * abre)); _alisa_beira(so)
    (cx, cy), (rx, ry) = contorno(H, z - 0.02, 0.030); P = pontos(so); k = np.clip((P[:, 2] - (z - 0.17)) / 0.14, 0, 1); k = k * k * (3 - 2 * k); r = np.sqrt(((P[:, 0] - cx) / rx) ** 2 + ((P[:, 1] - cy) / ry) ** 2); k = 1 - k * (1 - 1 / np.maximum(r, 1))     # em cima a aba fecha no corpo, debaixo do cinto: aberta, parecia um balde
    P[:, 0], P[:, 1] = cx + (P[:, 0] - cx) * k, cy + (P[:, 1] - cy) * k; poe_pontos(so, P); return veste(so, mat, 0.008, 1, v)


def _alisa_beira(o, voltas=14):
    """Passa a mão na beira do pano: o corte por faces deixava dentes de serra."""
    bm = bmesh.new(); bm.from_mesh(o.data); viz = {}
    for e in bm.edges:
        if e.is_boundary: a, b = e.verts; viz.setdefault(a, []).append(b); viz.setdefault(b, []).append(a)
    for _ in range(voltas):
        novo = {k: k.co.lerp((q[0].co + q[1].co) / 2, 0.5) for k, q in viz.items() if len(q) == 2}
        for k, c in novo.items(): k.co = c
    bm.to_mesh(o.data); bm.free(); return o


def cinto(H, v, mat, z, folga=0.045, larg=0.045, objs=None, perto=0.085):
    """Cinto: uma volta de pé em torno do corpo. objs = as roupas por baixo dele: aí ele encosta nelas, esticado como um cinto de verdade; sem elas, é uma volta oval com essa folga. perto = até onde procura a roupa (a manga caída ao lado não conta)."""
    (cx, cy), (rx, ry) = contorno(H, z, perto if objs else folga); A = [2 * math.pi * k / 72 for k in range(72)]
    if objs:
        P = np.concatenate([pontos(o) for o in objs]); P = P[np.abs(P[:, 2] - z) < 0.030]; P = P[((P[:, 0] - cx) / rx) ** 2 + ((P[:, 1] - cy) / ry) ** 2 < 1][:, :2] - (cx, cy)
        anel = [(cx + math.cos(a) * r, cy + math.sin(a) * r) for a in A for r in [min(max((P @ (math.cos(b), math.sin(b))).max(), 0.05) / max(math.cos(a - b), 1e-3) for b in [a + math.radians(g) for g in range(-60, 61, 5)]) + folga]]      # o fio esticado em volta: de cada lado, a reta que mais encosta
    else: anel = [(cx + rx * math.cos(a), cy + ry * math.sin(a)) for a in A]
    vs = [(x, y, z + 0.005 * math.sin(2 * a + 0.6) + s_ * larg / 2) for (x, y), a in zip(anel, A) for s_ in (-1, 1)]; n = len(anel); o = malha("cinto", vs, [(2 * k, 2 * ((k + 1) % n), 2 * ((k + 1) % n) + 1, 2 * k + 1) for k in range(n)], mat, True, v); e = o.modifiers.new("e", "SOLIDIFY"); e.thickness = 0.005; e.offset = 1; return o



def nelson():
    """Seu Nelson no portão: terno escuro, sobretudo até o joelho, chapéu, mãos juntas."""
    H = Corpo(dict(age=70, male=1.0, muscle=0.35, weight=0.55, height=0.45), 1.69); g = vazio(nome="nelson"); junta_pes(H, 0.20); H.gira("spine05", (0, 1, 0), 5); H.gira("spine02", (0, 1, 0), 8); r = H.joint("root")
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([r[0] + 0.24, s * 0.035, r[2] + 0.13]), (-0.6, s * 0.9, -0.4)); H.dedos(l, 0.6)
    H.assenta(); v = vazio(nome="v0", pai=g); pl = pele_mat("pele_velho", (0.50, 0.42, 0.36), 0.3); cor = (0.085, 0.075, 0.065); so = pano("sobretudo", tuple(0.50 * k for k in cor), 0.3, 70, 0.3); c = corpo_malha(H, pl); ab = aba_casaco(H, v, so, 0.40, c, abre=0.025); bpy.data.objects.remove(c, do_unlink=True)
    corpo_malha(H, pl, v, sem=T_.por_baixo("male_elegantsuit01")); olhos(H, v); T_.traje(H, "male_elegantsuit01", v, cor=0.35, suja=0.35, amassa=0.004, pecas=("baixo",)); pal = T_.traje(H, "male_elegantsuit01", v, cima=cor, suja=0.25, amassa=0.004, solta=0.006, pecas=("cima",))[0]; from gente4 import _cos; _cos(ab, pal, 0.004, 0.05, 0.10); tenis(H, v, liso("sapato", (0.012, 0.011, 0.01), 0.3, brilho=0.6), liso("sola_p", (0.010, 0.009, 0.008), 0.6))
    cabelo_curto(H, (0.42, 0.41, 0.39), v)
    t = _topo(H); chapeu(t.x, t.y - 0.005, t.z - 0.085, 0, v, 7); return g


def celia():
    """Dia seguinte: Célia no jardim, acenando."""
    H = Corpo(dict(age=39, male=0.0, muscle=0.4, weight=0.5, height=0.5), 1.63); g = vazio(nome="celia"); junta_pes(H, 0.16); T, S = H.joint("upperarm01.R"), H.joint("upperarm01.L"); H.braco("R", T + np.array([0.14, -0.20, 0.44]), (-0.2, -0.9, -0.5)); H.dedos("R", 0.05); H.braco("L", S + np.array([0.05, 0.13, -0.95 * _braco_len(H, "L")]), (-1.0, 0.25, 0)); H.dedos("L", 0.3)
    H.assenta(); pl = pele_mat("pele_celia", (0.50, 0.39, 0.32), 0.05); c = corpo_malha(H, pl); ve = _camisola(H, 0.40, 0.45, 1.0, 22, c, massa=0.22, pregas=0.03); veste(ve, pano("vestido_c", (0.30, 0.36, 0.46), 0.6, 26, 0.1), 0.004, 1, g); bpy.data.objects.remove(c, do_unlink=True)
    v = vazio(nome="v0", pai=g); H.gira("head", (1, 0, 0), 5); corpo_malha(H, pl, v); olhos(H, v); roupa(H, "sandalia", ("foot",), liso("sandalia", (0.16, 0.10, 0.06), 0.5), 0.008, 0, 0.1, v)
    cabelo_curto(H, (0.055, 0.032, 0.02), v, 0.014); q = H.junta("head"); cm = liso("rabo", (0.055, 0.032, 0.02), 0.5); t = bpy.data.textures.new("fio_c", "CLOUDS"); t.noise_scale = 0.016
    r = torno([(0.001, 0), (0.030, -0.015), (0.036, -0.07), (0.030, -0.16), (0.016, -0.25), (0.001, -0.29)], q.x, q.y + 0.125, q.z + 0.115, cm, 20, v, rx=-14); r.modifiers.new("s", "SUBSURF").render_levels = 2; d = r.modifiers.new("d", "DISPLACE"); d.texture = t; d.strength = 0.014; return g


def pes():
    """Só os pés e as canelas, descalços: para quem está enrolado em alguma coisa."""
    H = Corpo(VELHA, 1.66); g = vazio(nome="pes"); junta_pes(H, 0.13); H.assenta(); v = vazio(nome="v0", pai=g); o = corpo_malha(H, pele_mat("pele_pes", (0.50, 0.44, 0.39), 0.6), v); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[w for w in bm.verts if w.co.z > 0.40], context="VERTS"); bm.to_mesh(o.data); bm.free(); return g


def menino():
    """Davi, 8 anos, no jardim, de manhã."""
    H = Corpo(dict(age=8, male=0.9, muscle=0.4, weight=0.45, height=0.5), 1.27); g = vazio(nome="menino"); junta_pes(H, 0.14); bracos_baixos(H, 0.08, 0.02, 0.97); H.assenta(); v = vazio(nome="v0", pai=g)
    from gente3 import _larga, _sob_pano
    corpo_malha(H, pele_mat("pele_celia", (0.50, 0.39, 0.32), 0.05), v, sem=_sob_pano(H, 0.13, 0.66)); olhos(H, v); _larga(H, v, pano("camiseta_d", (0.52, 0.50, 0.44), 0.3, 100, 0.2), pano("short_d", (0.07, 0.09, 0.16), 0.3, 90, 0.2), "joelho", barra=-0.07, mangas=0.66, rodada=0.30, gola=(0.062, 0.034))
    roupa(H, "meia", ("foot", "lleg"), pano("meia_m", (0.62, 0.60, 0.56), 0.3, 110, 0.2), 0.005, 0.002, 0.08, v, lambda i: H.V0[i][2] < 0.17); tenis(H, v, liso("tenis_d", (0.075, 0.078, 0.085), 0.6)); cabelo_curto(H, (0.045, 0.028, 0.018), v, 0.013); return g


# ── de dia: Dona Zefa e o espelho coberto (viram GLB) ──────────────
CORES_ZEFA = dict(capa_cor=lambda z: 0.52 if z > 0.90 else 0.070 if z > 0.872 else 0.13, cortes=(0.90, 0.872), cores={"pele_zefa": 0.27, "lenco": 0.60, "cuia": 0.16, "sal": 0.95, "arruda": 0.10, "conta": 0.09}, pesos={"pele_zefa": 0.40, "lenco": 0.12, "arruda": 0.10})


def zefa(var=0):
    """A Rezadeira: 78 anos, blusa clara, saia escura até o chão, lenço na cabeça. 0 derrama o sal, 1 ergue o galho de arruda, 2 reza com o terço."""
    H = Corpo(dict(age=78, male=0.0, muscle=0.35, weight=0.64, height=0.4), 1.55); g = vazio(nome=f"zefa{var}"); junta_pes(H, 0.16)
    H.gira("spine05", (0, 1, 0), (9, 1, 5)[var]); H.gira("spine02", (0, 1, 0), (12, 3, 9)[var]); H.gira("neck01", (0, 1, 0), (16, -8, 18)[var])
    r, up, S, T = H.joint("root"), H.joint("spine03"), H.joint("upperarm01.L"), H.joint("upperarm01.R")
    if var == 0: H.braco("R", T + np.array([0.40, -0.03, -0.26]), (-0.5, -0.8, -0.5)); H.braco("L", np.array([r[0] + 0.26, 0.08, r[2] + 0.17]), (-0.5, 0.9, -0.5))
    elif var == 1: H.braco("R", T + np.array([0.25, -0.07, 0.39]), (-0.2, -0.9, -0.5)); H.braco("L", np.array([up[0] + 0.18, 0.02, up[2] - 0.04]), (-0.5, 0.9, -0.5))
    else: [H.braco(l, np.array([up[0] + 0.21, s * 0.020, up[2] + 0.02]), (-0.4, s * 0.9, -0.6)) for l, s in (("L", 1), ("R", -1))]
    for l, k in (("L", (0.55, 0.7, 0.12)[var]), ("R", (0.45, 0.8, 0.12)[var])): H.dedos(l, k)
    H.assenta(); pl = pele_mat("pele_zefa", (0.30, 0.20, 0.14), 0.2); c = corpo_malha(H, pl); ve = _camisola(H, 0.03, 0.88, 1.35, 22, c, massa=0.28, pregas=0.045); veste(ve, pano("capa", (0.5, 0.48, 0.44), 0.4, 70, 0.3), 0.004, 0, g)
    cat = _cats(); _malha_grupo(H, ["body"], "pele", pl, lambda i: cat[i] in ("head", "neck", "hand"), 0.0, g)
    B = MH.base(); V0 = H.V0; ez = np.mean([V0[sorted({i for f in B["f"][q] for i in f})].mean(0) for q in ("helper-l-eye", "helper-r-eye")], 0); h = V0[[i for i in cat if cat[i] == "head"]]; alt = h[:, 2].max() - ez[2]; xm = (h[:, 0].min() + h[:, 0].max()) / 2
    le = pano("lenco", (0.62, 0.60, 0.55), 0.4, 60, 0.2); roupa(H, "lenco", ("head",), le, 0.017, 0.008, 0.05, g, lambda i: V0[i][2] > ez[2] + alt * 0.34 or (V0[i][0] < xm + 0.004 and V0[i][2] > ez[2] - alt * 0.55), 1)
    t = _topo(H); [bola(0.030, t.x + s * 0.020, t.y + 0.105, t.z - 0.150 - k * 0.04, le, 1.0, 0.7, 1.5, g, "lenco", 12) for k, s in ((0, 0), (1, 1), (1, -1))]                       # o nó atrás
    mR, mL = H.junta("wrist.R", "tail"), H.junta("wrist.L", "tail"); sal, ar = liso("sal", (0.9, 0.9, 0.88), 0.9), liso("arruda", (0.10, 0.13, 0.08), 0.8); rnd = random.Random(7)
    if var == 0:
        torno([(0.02, 0), (0.062, 0.018), (0.080, 0.062), (0.074, 0.062), (0.050, 0.030), (0.001, 0.022)], mL.x - 0.01, mL.y - 0.035, mL.z - 0.012, liso("cuia", (0.2, 0.13, 0.08), 0.6), 18, g); x, y = mR.x, mR.y - 0.075
        tubo([(x, y, mR.z - 0.03), (x, y - 0.006, mR.z * 0.6), (x, y - 0.010, 0.02)], 0.0065, sal, g, "sal"); torno([(0.090, 0.0), (0.050, 0.012), (0.012, 0.030), (0.001, 0.033)], x, y - 0.01, 0.0, sal, 14, g)
    elif var == 1:
        vs, fs = [], []; a = mR + Vector((0, -0.03, 0.02))
        for k in range(46):                                                            # um maço de folhas miúdas
            d = Vector((rnd.uniform(-0.55, 0.55), rnd.uniform(-0.75, 0.15), 1)).normalized(); p = a + d * rnd.uniform(0.03, 0.30); l = Vector((rnd.uniform(-1, 1), rnd.uniform(-1, 1), rnd.uniform(-0.4, 0.4))).normalized() * rnd.uniform(0.014, 0.024); u = d * rnd.uniform(0.020, 0.036); n = len(vs); vs += [tuple(p - l), tuple(p - u * 0.6), tuple(p + l), tuple(p + u * 1.2)]; fs.append((n, n + 1, n + 2, n + 3))
        malha("arruda", vs, fs, ar, False, g); [tubo([tuple(a - Vector((0, 0, 0.06))), tuple(a + Vector((rnd.uniform(-0.06, 0.06), rnd.uniform(-0.10, 0.0), 0.22)))], 0.0035, ar, g) for _ in range(5)]
    else:
        q = (mL + mR) / 2 + Vector((0, -0.05, -0.01)); tubo([tuple(q + Vector((-0.012, 0, 0))), tuple(q + Vector((-0.045, -0.01, -0.13))), tuple(q + Vector((0, -0.015, -0.24))), tuple(q + Vector((0.045, -0.01, -0.13))), tuple(q + Vector((0.012, 0, 0)))], 0.0055, liso("conta", (0.08, 0.05, 0.03), 0.4), g)
    c.name = "tampa"; c.parent = g; return g


def espelho():
    """Espelho de corpo inteiro coberto com lençol, para dois Lavadores levarem para fora."""
    g = vazio(nome="espelho"); f = lambda c, e: math.copysign(abs(c) ** e, c); L_, E, A = 0.36, 0.085, 1.66

    def pega(u, v):
        a = 2 * math.pi * u; k = min(1.0, v / 0.10); ab = 0.30 + 0.70 * math.sqrt(max(0.0, 1 - (1 - k) ** 2)); d = 0.026 * v ** 1.4 * (math.sin(9 * a + 1.1) + 0.6 * math.sin(15 * a - v * 2) + 0.7 * math.sin(4 * a + 0.4)); x, y = f(math.cos(a), 0.42) * (L_ * (0.86 + 0.14 * ab) + d), f(math.sin(a), 0.42) * (E * ab + d * 1.2 + 0.035 * v)
        return (x, y, A * (1 - v) + 0.05 + 0.028 * v ** 3 * math.sin(3 * a + 0.7) + 0.02 * (1 - ab))
    grade("lencol", 120, 40, pega, pano("capa", (0.62, 0.60, 0.56), 0.4, 60, 0.3), g, 0.003); torno([(0.001, 0), (L_ * 0.80, 0.0), (L_ * 0.80, 0.01), (0.001, 0.012)], 0, 0, A + 0.02, pano("capa", (0.62, 0.60, 0.56)), 30, g).scale = (1, 0.20, 1); return g


def escada():
    """Escada de abrir, de madeira, com o rolo de cabo das câmeras pendurado. A frente (onde se sobe) é −Y."""
    g = vazio(nome="escada"); w = madeira("escada", (0.40, 0.29, 0.18), (0.26, 0.18, 0.11)); A = 1.36; e = liso("cabo_cam", (0.05, 0.05, 0.05), 0.6); f = liso("ferragem", (0.35, 0.35, 0.34), 0.4)
    lado = lambda t, s, y0, y1, a0, a1: (s * (a0 + (a1 - a0) * t), y0 + (y1 - y0) * t, A * t)
    for s in (1, -1):
        for y0, a0 in ((-0.34, 0.27), (0.36, 0.25)):
            p, q = lado(0, s, y0, 0.0, a0, 0.17), lado(1, s, y0 * 0.10, 0.0, a0, 0.17); p = (p[0], y0, 0.0); q = (q[0], y0 * 0.10, A); m = [(p[i] + q[i]) / 2 for i in range(3)]; d = Vector(q) - Vector(p); o = caixa(0.030, 0.062, d.length, 0, 0, 0, w, 0.004, pai=g); o.rotation_mode = "QUATERNION"; o.rotation_quaternion = Vector((0, 0, 1)).rotation_difference(d); o.location = p
    for k in range(1, 6): t = k / 5.6; caixa(2 * (0.27 - 0.10 * t) + 0.02, 0.105, 0.022, 0, -0.34 + 0.306 * t, A * t, w, 0.004, pai=g)
    for t in (0.22, 0.72): caixa(2 * (0.25 - 0.08 * t), 0.022, 0.045, 0, 0.36 - 0.324 * t, A * t, w, 0.003, pai=g)
    caixa(0.42, 0.20, 0.026, 0, 0.0, A, w, 0.005, pai=g)
    for s in (1, -1): tubo([(s * 0.235, -0.20, 0.55), (s * 0.235, 0.0, 0.50), (s * 0.235, 0.21, 0.55)], 0.005, f, g)
    x, y, z = 0.29, -0.05, 0.98                                                          # o rolo de cabo, pendurado no topo
    for k in range(7):
        r = 0.118 + 0.009 * (k % 3); tubo([(x + 0.010 * (k - 3), y + r * math.cos(i * math.pi / 9), z - 0.02 + r * 1.22 * math.sin(i * math.pi / 9)) for i in range(19)], 0.0062, e, g)
    tubo([(x, y - 0.02, z + 0.12), (x - 0.03, y, A + 0.01), (x - 0.10, y + 0.02, A + 0.034)], 0.0062, e, g); return g


# ── Lavadores ──────────────────────────────────────────────────────
def lavador(var=0, sentado=False, tampa=False):
    """Capa cinza até o chão, capuz, máscara de pano sem rosto. var muda altura, ombro e o que carrega; 4 = o quinto (crachá 12); 5 = o que instala as câmeras, com as mãos na lente."""
    alt = (1.82, 1.72, 1.90, 1.76, 1.78, 1.80)[var]; H = Corpo(dict(age=45, male=1.0, muscle=0.45, weight=(0.5, 0.65, 0.4, 0.5, 0.45, 0.5)[var], height=0.6), alt); g = vazio(nome=f"lavador{var}"); ce = pano("capa", (0.20, 0.20, 0.195), 0.5, 70, 0.35)
    if sentado: senta(H, 84, 82, 7); assento(H, 0.45)
    else: junta_pes(H, 0.18)
    H.gira("neck01", (0, 1, 0), -6 if var == 5 else 14 if not sentado else 24); r = H.joint("root"); up = H.joint("spine03")
    for l, s in (("L", 1), ("R", -1)):
        if var == 5: S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.40, -s * 0.045, 0.17 if s == 1 else 0.10]), (-0.3, s * 0.9, -0.7)); H.dedos(l, 0.45); continue
        if sentado: q = H.joint("lowerleg01." + l); H.braco(l, np.array([q[0] - 0.10, q[1], q[2] + 0.07]), (-0.6, s * 0.9, -0.3))
        elif s == -1 and var in (0, 2, 3): S = H.joint("upperarm01." + l); H.braco(l, S + np.array([0.10, s * 0.13, -0.96 * _braco_len(H, l)]), (-1, s * 0.4, 0))
        else: H.braco(l, np.array([up[0] + 0.20, s * (0.105 if var == 1 else 0.05), r[2] + 0.14]), (-0.5, s * 0.9, -0.5))
        H.dedos(l, 0.75)
    if not sentado: H.assenta()
    c = corpo_malha(H, pele_mat()); hd = H.junta("head"); om = (H.junta("upperarm01.L") + H.junta("upperarm01.R")) / 2; q = hd + Vector((0, 0.0, 0.10))
    capuz = [funil((0, 0), [(om.z - 0.30, 0.345, 0.245, om.x, om.y - 0.01), (om.z - 0.16, 0.330, 0.222, om.x, om.y - 0.005), (om.z - 0.03, 0.288, 0.188, om.x, om.y), (om.z + 0.045, 0.190, 0.150, om.x, (om.y + q.y) / 2), (q.z - 0.115, 0.126, 0.140, q.x, q.y + 0.01), (q.z + 0.01, 0.136, 0.158, q.x, q.y + 0.014), (q.z + 0.10, 0.116, 0.150, q.x, q.y + 0.034), (q.z + 0.160, 0.045, 0.085, q.x, q.y + 0.070)], 64, sobe=4, pregas=0.012)]
    if sentado: cam = _vestido_sentado(H, c, 0.10, 14, mangas=0.5, solto=0.04); ex = volume(capuz, 0.014, "capuz", 4)
    else: cam = _camisola(H, 0.035, 0.5, 1.25, 22, c, massa=0.3, extra=(), pregas=0.03); ex = volume(capuz, 0.014, "capuz", 4)
    # abre a frente do capuz e a barra da murça
    recorta(ex, lambda p, n: (p.y < q.y - 0.045 and ((p.x - q.x) / 0.098) ** 2 + ((p.z - (q.z - 0.010)) / 0.145) ** 2 < 1) or (n.z < -0.6 and p.z < om.z - 0.26)); veste(cam, ce, 0.004, 0, g); veste(ex, ce, 0.007, 1, g); yo, yc = (abs(float(H.J[H.bones[b]["head"]][1])) for b in ("upperarm01.L", "lowerarm01.L")); roupa(H, "mangas", ("uarm", "larm"), ce, 0.030, 0.020, 0.08, g, lambda i: abs(H.V0[i][1]) > yo + 0.45 * (yc - yo), 0)
    ms = pano("mascara", (0.60, 0.585, 0.54), 0.5, 90, 0.35); dm = 0.0

    def rosto(u, v):                                                                  # pano esticado sobre um rosto: só o relevo do nariz e das órbitas
        a = (u - 0.5) * 2.5; b = (v - 0.5) * 2.45; x = math.sin(a) * math.cos(b) * 0.094; z = math.sin(b) * 0.150; y = -math.cos(a) * math.cos(b) * 0.112; nz = 0.017 * math.exp(-((x / 0.017) ** 2 + ((z + 0.012) / 0.035) ** 2)); ob = 0.012 * sum(math.exp(-(((x - s * 0.034) / 0.02) ** 2 + ((z - 0.026) / 0.017) ** 2)) for s in (-1, 1)); bo = 0.005 * math.exp(-((x / 0.03) ** 2 + ((z + 0.07) / 0.008) ** 2))
        return (q.x + x, q.y - 0.018 + y - nz + ob + bo, q.z - 0.012 + z)
    grade("mascara", 40, 44, rosto, ms, g, 0.003); lu = liso("luva_l", (0.045, 0.045, 0.045), 0.7)
    if var == 5: lv = roupa(H, "luva", ("hand",), lu, 0.0032, 0.0011, 0.022, g, None, 2); lv.modifiers["lis"].iterations = 2; lv.modifiers.remove(lv.modifiers["esp"]); _alisa_beira(lv, 40)      # colada na lente: os dedos aparecem um por um e a borracha enruga
    else: roupa(H, "luva", ("hand",), lu, 0.006, 0, 0.1, g, None, 0)
    if not sentado: roupa(H, "bota", ("foot",), lu, 0.012, 0, 0.1, g, None, 0)
    if var == 1 and not sentado:                                                          # o saco de sal, abraçado
        m = (H.junta("wrist.L", "tail") + H.junta("wrist.R", "tail")) / 2; torno([(0.02, 0), (0.085, 0.012), (0.118, 0.07), (0.122, 0.14), (0.098, 0.215), (0.045, 0.262), (0.034, 0.285), (0.062, 0.33), (0.050, 0.345), (0.001, 0.30)], m.x, m.y - 0.045, m.z - 0.165, pano("saco", (0.46, 0.42, 0.34), 0.7, 40, 0.3), 26, g)
    if var in (0, 2, 3) and not sentado:
        m = H.junta("wrist.R", "tail"); b = vazio(m.x - 0.01, m.y - 0.02, 0, 0, "carga", g)
        if var == 0: torno([(0.115, 0.14), (0.145, 0.44), (0.15, 0.44), (0.12, 0.14)], 0, 0, 0, liso("zinco", (0.34, 0.34, 0.34), 0.4), 20, b); tubo([(-0.147, 0, 0.43), (-0.1, 0, m.z - 0.07), (0, 0, m.z - 0.035), (0.1, 0, m.z - 0.07), (0.147, 0, 0.43)], 0.006, lu, b)
        if var == 2: [torno(p, 0, 0, 0, liso("latao_t", (0.34, 0.28, 0.17), 0.35), 18, b) for p in ([(0.03, 0.20), (0.075, 0.25), (0.082, 0.31), (0.07, 0.34)], [(0.072, 0.35), (0.05, 0.40), (0.012, 0.44), (0.012, 0.46)])]; [tubo([(math.cos(k * 2.09) * 0.075, math.sin(k * 2.09) * 0.075, 0.34), (0, 0, m.z - 0.05)], 0.004, lu, b) for k in range(3)]
        if var == 3: tubo([(0.0, -0.02, 0.06), (0.0, 0.0, m.z), (0.0, 0.03, 1.36)], 0.014, madeira("cabo", (0.2, 0.13, 0.08), (0.12, 0.08, 0.05)), b); grade("vassoura", 24, 6, lambda u, v: ((u - 0.5) * (0.16 + 0.22 * v), -0.02 + 0.02 * math.sin(u * 40), 0.30 - 0.28 * v), pano("palha", (0.42, 0.34, 0.2), 0.8, 30, 0.3), b, 0.03)
    if var == 4 and os.path.isfile(os.path.join(RAIZ, "build", "tex", "cracha12.png")): q2 = H.junta("spine02"); caixa(0.085, 0.006, 0.12, q2.x + 0.06, q2.y - 0.20, q2.z - 0.02, M("papel"), 0.004, pai=g)
    if tampa: bola(0.1, q.x, q.y + 0.034, q.z + 0.058, ce, 1.0, 1.32, 0.95, g).name = "tampa_capuz"      # às vezes o alto do capuz fica aberto na malha: isto fecha
    if tampa: c.name = "tampa"; c.parent = g                                             # o corpo por dentro, para fechar a casca na exportação
    else: bpy.data.objects.remove(c, do_unlink=True)
    return g


def _grava_glb(me, ao, arq, normais=None):
    """GLB escrito à mão (o exportador do Blender 4.0 quebra com cor por canto): posição, normal, cor (R pano, G oclusão) e índices."""
    import json, struct
    N = len(me.vertices); P = np.empty(N * 3, np.float32); me.vertices.foreach_get("co", P); P = P.reshape(-1, 3); V = np.array([v.normal for v in me.vertices], np.float32) if normais is None else normais; troca = lambda a: np.stack([a[:, 0], a[:, 2], -a[:, 1]], 1).astype("<f4")
    C = np.zeros((N, 4), np.float32); C[:, 1] = ao; C[:, 3] = 1; ca = me.color_attributes["Col"].data; T = []
    for p in me.polygons:
        T.append([me.loops[l].vertex_index for l in p.loop_indices])
        for l in p.loop_indices: C[me.loops[l].vertex_index, 0] = ca[l].color[0]
    P, V = troca(P), troca(V); V /= np.maximum(np.linalg.norm(V, axis=1, keepdims=True), 1e-6); I = np.array(T, "<u4").ravel(); C8 = (C.clip(0, 1) * 65535).astype("<u2"); partes = [P.tobytes(), V.tobytes(), C8.tobytes(), I.tobytes()]; vistas, o = [], 0
    for k, b in enumerate(partes): vistas.append({"buffer": 0, "byteOffset": o, "byteLength": len(b), "target": 34963 if k == 3 else 34962}); o += len(b)
    J = {"asset": {"version": "2.0", "generator": "vigia13"}, "scene": 0, "scenes": [{"nodes": [0]}], "nodes": [{"mesh": 0, "name": "figura"}], "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "NORMAL": 1, "COLOR_0": 2}, "indices": 3}]}], "buffers": [{"byteLength": o}], "bufferViews": vistas,
         "accessors": [{"bufferView": 0, "componentType": 5126, "count": N, "type": "VEC3", "min": P.min(0).tolist(), "max": P.max(0).tolist()}, {"bufferView": 1, "componentType": 5126, "count": N, "type": "VEC3"}, {"bufferView": 2, "componentType": 5123, "normalized": True, "count": N, "type": "VEC4"}, {"bufferView": 3, "componentType": 5125, "count": len(I), "type": "SCALAR"}]}
    j = json.dumps(J, separators=(",", ":")).encode(); j += b" " * (-len(j) % 4); B = b"".join(partes); os.makedirs(os.path.dirname(arq), exist_ok=True)
    with open(arq, "wb") as f: f.write(struct.pack("<4sII", b"glTF", 2, 28 + len(j) + len(B)) + struct.pack("<I4s", len(j), b"JSON") + j + struct.pack("<I4s", len(B), b"BIN\0") + B)


def _so_por_fora(t, bv, dirs):
    """Tira as faces que ninguém vê (o avesso da máscara)."""
    fora = []
    for f in t.faces:
        n = f.normal; c = f.calc_center_median() + n * 0.0015
        if sum(bv.ray_cast(c, d, 1.3)[0] is None for d in dirs if d.dot(n) > 0.12) < 2: fora.append(f)
    bmesh.ops.delete(t, geom=fora, context="FACES")


def _fatia(me, alturas):
    """Corta a malha reta nessas alturas e solta os dois lados: a cor muda de uma vez."""
    t = bmesh.new(); t.from_mesh(me)
    for h in alturas:
        bmesh.ops.bisect_plane(t, geom=t.verts[:] + t.edges[:] + t.faces[:], plane_co=(0, 0, h), plane_no=(0, 0, 1), dist=1e-5)
        bmesh.ops.split_edges(t, edges=[e for e in t.edges if all(abs(v.co.z - h) < 1e-4 for v in e.verts)])
    n = bpy.data.meshes.new("fatia"); t.to_mesh(n); t.free(); return n


def exporta_glb(g, arq, tris=5200, capa_cor=0.20, cores=None, pesos=None, cortes=()):
    """Malha leve com cor de vértice: R = cor do pano, G = oclusão. É o que o shader da figura lê. As peças da capa viram uma casca só."""
    from mathutils.bvhtree import BVHTree
    import casca as K
    sc = bpy.context.scene; bpy.context.view_layer.update(); pecas = [o for o in filhos(g) if o.type in ("MESH", "CURVE")]; tampa = [o for o in pecas if o.name.startswith("tampa")]; pecas = [o for o in pecas if o not in tampa]; mat = lambda o: (o.data.materials[0].name if o.data.materials and o.data.materials[0] else "").split(".")[0]
    dg = bpy.context.evaluated_depsgraph_get(); bm = bmesh.new(); lay = bm.loops.layers.float_color.new("Col"); tudo = bmesh.new(); rnd = random.Random(4); dirs = []
    while len(dirs) < 40:
        d = Vector((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1)))
        if d.length > 0.1: dirs.append(d.normalized())
    for o in pecas: me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); tudo.from_mesh(me)
    bvt = BVHTree.FromBMesh(tudo); tudo.free()

    def junta(m2, cor, barra):
        n0 = len(bm.faces); bm.from_mesh(m2); bm.faces.ensure_lookup_table()
        for f in bm.faces[n0:]:
            f.smooth = True
            c = cor(f.calc_center_median().z) if callable(cor) else cor
            for l in f.loops: z = l.vert.co.z; l[lay] = (c * (0.72 + 0.28 * min(1, max(0, z / 0.55)) if barra else 1), 1, 0, 1)
    pano_ = [o for o in pecas if mat(o) == "capa"]; capa = 0
    if pano_: pele, kd, nd = K.casca(pano_, tampa, [o for o in pecas if o.name.split(".")[0] in ("mascara", "luva", "bota", "pele", "lenco")], tris=int(tris)); pele = _fatia(pele, cortes) if cortes else pele; junta(pele, capa_cor, True); capa = len(pele.vertices)
    for o in pecas:
        n = mat(o)
        if n == "capa": continue
        me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); me.transform(o.matrix_world); t = bmesh.new(); t.from_mesh(me)
        if n == "mascara" or o.name.split(".")[0] == "pele": _so_por_fora(t, bvt, dirs)
        for w in [v for v in t.verts if not v.link_faces]: t.verts.remove(w)
        alvo = {"mascara": 0.16, **(pesos or {})}.get(n, 0.06) * tris; t.to_mesh(me); t.free(); q = bpy.data.objects.new("t", me); sc.collection.objects.link(q); tn = sum(len(p.vertices) - 2 for p in me.polygons)
        if tn > alvo: q.modifiers.new("d", "DECIMATE").ratio = max(0.01, alvo / tn)
        bpy.context.view_layer.update(); junta(bpy.data.meshes.new_from_object(q.evaluated_get(bpy.context.evaluated_depsgraph_get())), {"mascara": 0.60, "luva_l": 0.045, "zinco": 0.34, "latao_t": 0.27, "palha": 0.34, "cabo": 0.13, "papel": 0.62, "saco": 0.38, **(cores or {})}.get(n, 0.2), False); bpy.data.objects.remove(q, do_unlink=True)
    bmesh.ops.triangulate(bm, faces=bm.faces); me = bpy.data.meshes.new("figura"); bm.to_mesh(me); bm.free(); o = bpy.data.objects.new("figura", me); sc.collection.objects.link(o); bpy.context.view_layer.update(); bv = BVHTree.FromObject(o, bpy.context.evaluated_depsgraph_get()); NV = np.array([v.normal for v in me.vertices], np.float32)
    for i in range(capa): j = kd.find(me.vertices[i].co)[1]; NV[i] = nd[j]                 # as normais vêm da casca densa: as dobras continuam lendo na luz
    ao = []
    for v in me.vertices:
        n = Vector(NV[v.index]); s = t = 0.0
        for d in dirs:
            c = d.dot(n)
            if c <= 0.05: continue
            t += c
            if bv.ray_cast(v.co + n * 0.008, d, 0.6)[0] is None: s += c
        ao.append(0.35 + 0.65 * (s / max(t, 1e-3)))
    _grava_glb(me, ao, arq, NV)
    print("GLB", os.path.basename(arq), len(me.polygons), "tri", os.path.getsize(arq) // 1024, "KB", flush=True)
