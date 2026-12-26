"""CAM 9 · Jardim dos fundos: as aparições da rodada 7 (noites 2 e 3). As figuras próprias estão em gente7_jardim.py; as fichas, em tools/dados/novas/jardim.txt."""
from comodo_jardim import *
import comodo_jardim as C
from medo import escurece
import numpy as np

PI2 = 2 * math.pi


# ── ajudantes ──────────────────────────────────────────────────────
def _z(x, y, dz=0.0): return (x, y, altura(x, y) + dz)
def _terra(): return textura("terra_horta", "excavated_soil_wall", 1.1, (0.92, 0.88, 0.84), rel=3.0, rugos=1.0)
def _suave(t): t = max(0.0, min(1.0, t)); return t * t * (3 - 2 * t)
def _todos(o): return [o] + [n for c in o.children for n in _todos(c)]
def _filhos_de(g, nome): return [o for o in g.children if o.name.split(".")[0] == nome]


def _limpa(N, m, *areas):
    """Nenhum capim brota por dentro do que apareceu. areas = (x, y, raio)."""
    m.esconder(*[o for o in N["capim"].children if any((o.location.x - a) ** 2 + (o.location.y - b) ** 2 < r * r for a, b, r in areas)])


def _gente(m, nome, x, y, v=0, rz=None, dz=0.0, luz=0.35, expo=1.0, alto=1.1, pai=None, esc=1.0):
    """Uma figura de pé no quintal, de frente para a câmera se rz não disser outra coisa, com a claridade que a separa do fundo."""
    g = figura(nome, x, y, altura(x, y) + dz, olha_camera(CAM, x, y) if rz is None else rz, v, pai); g.scale = (esc,) * 3; m.novo(g)
    if luz: clareia(m, g, CAM, luz, expo, alvo=(x, y, altura(x, y) + dz + alto))
    return g


def _monte(m, x, y, rx, ry, h, sem=1, rz=0.0, furo=0.0, mat=None, pai=None, chao=True):
    """Terra solta em cima do chão, de beira irregular. furo > 0 = com um buraco preto no meio (fração do raio). chao = False: sobre um plano, em coordenadas do pai."""
    f0 = sem * 1.73; c, s = math.cos(rad(rz)), math.sin(rad(rz)); al = altura if chao else (lambda a, b: 0.0)

    def P(u, v):
        a = PI2 * u; w = furo + (1 - furo) * v; r = w * (1 + 0.10 * math.sin(3 * a + f0) + 0.07 * math.sin(5 * a + 2 * f0)); X, Y = rx * r * math.cos(a), ry * r * math.sin(a); k = math.sin(math.pi * min(1, 0.16 + 0.84 * v)) ** 0.8 if furo else max(0.0, 1 - v * v) ** 0.8
        z = h * k + (0.30 * h + 0.012) * noise.noise((X * 8, Y * 8, f0)) * (1 - v) + 0.010 * noise.noise((X * 26, Y * 26, f0)); x_, y_ = x + X * c - Y * s, y + X * s + Y * c; return (x_, y_, al(x_, y_) + z - 0.016 * (v > 0.98))
    o = grade("monte_terra", 52, 14, P, mat or _terra(), pai, 0.0, False); m.novo(o) if pai is None else None
    if furo:
        Q = [P(k / 40, 0.0) for k in range(40)]; z = sum(q[2] for q in Q) / 40; b = malha("fundo_breu", [(q[0], q[1], al(q[0], q[1]) + 0.007) for q in Q], [tuple(range(40))], M("breu"), False, pai); m.novo(b) if pai is None else None
    return o


def _molhado(m, x, y, rx, ry, sem=1, mat=None, rz=0.0):
    """Poça rasa que acompanha as ondas do chão."""
    f0 = sem * 2.1; c, s = math.cos(rad(rz)), math.sin(rad(rz))

    def P(u, v): a = PI2 * u; r = v * (1 + 0.13 * math.sin(3 * a + f0) + 0.08 * math.sin(5 * a + 2 * f0) + 0.05 * math.sin(9 * a)); X, Y = rx * r * math.cos(a), ry * r * math.sin(a); p = (x + X * c - Y * s, y + X * s + Y * c); return (*p, altura(*p) + 0.011 - 0.010 * v ** 6)
    o = grade("poca_j", 60, 8, P, mat or _agua(), None, 0.0, True); o.visible_shadow = False; m.novo(o); return o


def _agua(): return liso("agua_j", (0.012, 0.012, 0.013), 0.05, brilho=1.0)
def _jorro(): return liso("jorro_j", (0.60, 0.62, 0.64), 0.10, brilho=1.0)
def _cortina_mat(q=0.0):
    """Água caindo: fios de larguras diferentes, com o cimento aparecendo entre eles. A cada quadro o desenho desce."""
    import base
    nome = "cortina_j%03d" % round(q * 100)
    if nome in base._mats: return base._mats[nome]
    t, nt, n, L, b = base.novo_mat(nome); tc = n.new("ShaderNodeTexCoord"); mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (30, 0.0, 1.5); mp.inputs["Location"].default_value = (0, 0, 7.3 * q); no = n.new("ShaderNodeTexNoise"); no.inputs["Scale"].default_value = 1.0; no.inputs["Detail"].default_value = 3.0
    r1 = n.new("ShaderNodeValToRGB"); r1.color_ramp.elements[0].position = 0.40; r1.color_ramp.elements[1].position = 0.58; r1.color_ramp.elements[0].color = (0.10, 0.10, 0.10, 1); r1.color_ramp.elements[1].color = (0.95, 0.95, 0.95, 1)
    r2 = n.new("ShaderNodeValToRGB"); r2.color_ramp.elements[0].position = 0.44; r2.color_ramp.elements[1].position = 0.70; r2.color_ramp.elements[0].color = (0.16, 0.165, 0.17, 1); r2.color_ramp.elements[1].color = (0.80, 0.82, 0.84, 1)
    L.new(tc.outputs["Object"], mp.inputs[0]); L.new(mp.outputs[0], no.inputs["Vector"]); L.new(no.outputs["Fac"], r1.inputs[0]); L.new(no.outputs["Fac"], r2.inputs[0]); L.new(r1.outputs[0], b.inputs["Alpha"]); L.new(r2.outputs[0], b.inputs["Base Color"]); b.inputs["Roughness"].default_value = 0.14; b.inputs["Specular IOR Level"].default_value = 1.0; base._mats[nome] = t; return t


def _afoga(f, z):
    """O que passaria do fundo do tanque fica achatado nele, debaixo da água escura: nada aparece por baixo do tanque."""
    bpy.context.view_layer.update()
    for o in _todos(f):
        if o.type not in ("MESH", "CURVES") or o.hide_render: continue
        o.data = o.data.copy(); d = o.data; M_ = np.array(o.matrix_world, float).reshape(4, 4); fio = o.type == "CURVES"; P = np.zeros(3 * (len(d.attributes["position"].data) if fio else len(d.vertices)), np.float32); d.attributes["position"].data.foreach_get("vector", P) if fio else d.vertices.foreach_get("co", P); W = P.reshape(-1, 3) @ M_[:3, :3].T + M_[:3, 3]; W[:, 2] = np.maximum(W[:, 2], z); I = np.linalg.inv(M_); poe_pontos(o, W @ I[:3, :3].T + I[:3, 3])


def _cova_estaca(m): x, y = ESPANTALHO; _monte(m, x, y, 0.21, 0.19, 0.055, 7, furo=0.42)


# ── lote 1 ─────────────────────────────────────────────────────────
def _torneira(N, m, q=0):
    """O registro gira sozinho, a bacia enche até a beira e a água desce pela frente do tanque e se espalha no chão."""
    t = N["tanque"]; m.mover(N["registro"], (0, 0, 0), (0, 0, 330 * _suave(q / 0.16))); sobe = 0.197 * _suave((q - 0.05) / 0.42); m.mover(N["agua_tanque"], (0, 0, sobe)); ni = 0.700 + sobe; g = vazio(0, 0, 0, 0, "agua_nova", t); m.novo(g); ja = _jorro(); W, D = 1.34, 0.62
    if q > 0.02:
        ab = min(1, 0.45 + q * 4); tubo([(0.330, 0.180, 1.225), (0.333, 0.178, 1.05), (0.331, 0.176, ni - 0.01)], 0.0205 * ab, ja, g, "fio", res=3); tubo([(0.338, 0.172, 1.215), (0.345, 0.170, 1.02), (0.326, 0.170, ni - 0.01)], 0.010 * ab, ja, g, "fio", res=3); es = liso("espuma_j", (0.55, 0.57, 0.58), 0.5)
        for k in range(9): a = k * 2.4; bola(0.022 + 0.010 * (k % 3), 0.331 + 0.055 * math.cos(a), 0.174 + 0.045 * math.sin(a), ni + 0.002, es, sz=0.35, pai=g, seg=10)
    k = (q - 0.48) / 0.52
    if k > 0:
        de = min(1.7, k * 3.4); f = -D / 2 - 0.008; mo = liso("cimento_molhado", (0.050, 0.049, 0.047), 0.16, brilho=0.9); cai = lambda u: min(1.0, de * (0.78 + 0.16 * math.sin(u * 17 + 1) + 0.10 * math.sin(u * 41)))
        grade("lamina_agua", 30, 24, lambda u, v: (0.02 + 0.60 * u, f - 0.004 - 0.006 * noise.noise((u * 9, v * 3, 1.0)), 0.912 * (1 - v * cai(u))), mo, g)
        grade("beira_agua", 26, 5, lambda u, v: (0.02 + 0.60 * u, f + 0.075 * v, 0.905 + 0.006 * math.sin(math.pi * v)), ja, g)
        for h, (a, b0) in enumerate(((0.012, 0.030), (0.034, 0.075))): grade("cortina_agua", 60, 30, lambda u, v: (0.02 + 0.60 * u + (0.5 - u) * 0.07 * v * (1 + h) + 0.006 * math.sin(u * 60 + v * 9), f - a - b0 * v ** 0.7 - 0.008 * math.sin(u * 34 + 2 * h), 0.909 * (1 - v * cai(u + 0.13 * h))), _cortina_mat(round(q + 0.31 * h, 2)), g, 0.0, True)
        if k > 0.30:
            r = random.Random(int(q * 100)); es2 = liso("espuma_j", (0.55, 0.57, 0.58), 0.5)
            for j in range(26): bola(r.uniform(0.010, 0.026), 0.03 + 0.58 * r.random(), f - 0.05 - 0.10 * r.random(), 0.014, es2, sz=0.45, pai=g, seg=8)
        _molhado(m, -2.62 + 0.10 * k, 4.24 - 0.22 * k, 0.28 + 0.92 * k, 0.16 + 0.46 * k, 3); _limpa(N, m, (-2.6, 4.1, 0.95))


def _porta_casinha(N, m, q=0):
    """A taramela gira e a porta de coração abre devagar, até encostar na parede."""
    m.mover(N["taramela"], (0, 0, 0), (0, 86 * _suave(q / 0.14), 0)); m.mover(N["porta_casinha"], (0, 0, 0), (0, 0, -112 * _suave((q - 0.08) / 0.92)))


def _levanta(N, m, q=0):
    """Um homem de terno deitado no chão, as mãos no peito. A cabeça vira, e ele se senta de uma vez, a boca aberta."""
    x, y = -0.70, 3.98; _gente(m, "jar_defunto", x, y, int(q), 90, 0.0, 0.40, 1.0, 0.45); _limpa(N, m, (x - 0.5, y, 0.7), (x + 0.4, y, 0.7))


PERTO = [(-0.03, 4.98), (-0.42, 4.05), (-0.34, 2.92)]


def _esp_perto(N, m, q=0):
    """O espantalho saiu do lugar: cada vez que se volta à câmera, a estaca está fincada mais perto. A última, no cimento da calçada."""
    x, y = PERTO[int(q)]; z = CALC if y < CALCY else altura(x, y); m.mover(N["espantalho"], (x, y, z), (0, 0, olha_camera(CAM, x, y) + 24), abs_=True); m.mover(N["esp_cabeca"], (0, 0, 0), ((-8, -20, -34)[int(q)], 9, -8)); _cova_estaca(m)
    if int(q) < 2: _monte(m, x, y, 0.20, 0.17, 0.07, 3); _limpa(N, m, (x, y, 0.45))


def _esp_gira(N, m, q=0): m.mover(N["esp_cabeca"], (0, 0, 0), (0, 0, 45 * q))


DONO = [(-2.60, 12.36), (-2.42, 8.55), (-0.42, 4.12)]


def _dono(N, m, q=0):
    """O homem de terno claro: primeiro atrás do portãozinho, depois na trilha, depois embaixo da câmera, o chapéu na mão."""
    k = int(q); x, y = DONO[k]; _gente(m, "jar_joaquim", x, y, k, luz=(0.75, 0.45, 0.30)[k], alto=1.2); _limpa(N, m, (x, y, 0.45))
    if k: m.mover(N["portao"], (0, 0, 0), (0, 0, 78))


def _maos(N, m, q=0):
    """No lugar de cada couve, uma mão. Doze, e todas se mexem."""
    bpy.context.view_layer.update(); rnd = random.Random(12); g = vazio(0, 0, 0, 0, "maos_horta"); P = [tuple(c.matrix_world.translation) for c in N["couves"]]; m.esconder(*N["couves"])
    for k, (x, y, z) in enumerate(P):
        x += 0.16 * ((-1.24 if x < 0 else 1.30) - x); y -= 0.25; f0 = k * 2.37; s = math.sin(PI2 * q / 6 + f0); a = vazio(x, y, z + 0.425 + 0.045 * s, olha_camera(CAM, x, y) + rnd.uniform(-40, 40) + 9 * math.sin(PI2 * q / 6 + f0 + 1.2), "mao_t", g); a.rotation_euler[0] = rad(rnd.uniform(-10, 12) + 7 * s); a.rotation_euler[1] = rad(rnd.uniform(-12, 12) + 8 * math.sin(PI2 * q / 6 + f0 + 2.0)); f = figura("mao", 0, 0, 0, 0, 0, a); f.scale = (2.50 * (1 if k % 2 else -1), 2.25, 2.50); f.rotation_euler = (rad(-90), 0, 0); _monte(m, 0, 0, 0.23, 0.18, 0.085, k + 2, pai=g, chao=False).location = (x, y, z - 0.012)
    m.novo(g); clareia(m, g, CAM, 1.9, 1.3, alvo=(0.0, 5.6, 0.4))


ELA = [(1.42, 8.72), (-0.72, 3.98)]


def _ela(N, m, q=0): x, y = ELA[int(q)]; _gente(m, "ela_olha", x, y, 0, luz=0.30, expo=1.2); _limpa(N, m, (x, y, 0.5))


def _galinheiro(N, m, q=0):
    """A porta do galinheiro aberta, o poleiro vazio, um rastro de penas até o meio do quintal."""
    m.esconder(*N["galinhas"]); m.mover(N["porta_galinheiro"], (0, 0, 0), (0, 0, -104)); rnd = random.Random(8); V, F = [], []; pe = liso("pena_solta", (0.74, 0.73, 0.69), 0.8)
    for k in range(92):
        t = rnd.random() ** 1.3; x = 3.72 - 3.1 * t + rnd.gauss(0, 0.20 + 0.12 * t); y = 6.92 - 0.72 * t + rnd.gauss(0, 0.16) if t > 0.12 else rnd.uniform(6.75, 7.10); a, L = rnd.uniform(0, 6.28), rnd.uniform(0.075, 0.140); w = L * 0.17; ca, sa = math.cos(a), math.sin(a); o = len(V); cu = rnd.uniform(-0.3, 0.3)
        for i in range(7): s = i / 6; b = w * math.sin(math.pi * (0.10 + 0.86 * s)) ** 0.7 * (i < 6); X = (s - 0.5) * L; c0 = cu * L * (s - 0.5) ** 2; [V.append((x + X * ca - (c0 + j * b) * sa, y + X * sa + (c0 + j * b) * ca, altura(x, y) + 0.014 + 0.030 * (s - 0.4) ** 2)) for j in (-1, 1)]
        F += [(o + 2 * i, o + 2 * i + 1, o + 2 * i + 3, o + 2 * i + 2) for i in range(6)]
    m.novo(malha("penas", V, F, pe, False))


def _couves(N, m, q=0):
    """A horta arrancada: doze covinhas na terra e nenhuma folha no chão."""
    bpy.context.view_layer.update(); P = [tuple(c.matrix_world.translation) for c in N["couves"]]; m.esconder(*N["couves"]); g = vazio(0, 0, 0, 0, "covinhas"); m.novo(g)
    for k, (x, y, z) in enumerate(P): b = vazio(x, y, z + 0.006, 0, "covinha", g); _monte(m, 0, 0, 0.235, 0.205, 0.075, k + 3, furo=0.46, pai=b, chao=False)


def _carrinho(N, m, q=0):
    """O carrinho de mão tombado de lado, a terra derramada, e a enxada em pé, fincada no meio do caminho."""
    x, y = 0.62, 4.16; m.mover(N["carrinho"], _z(x, y, 0.335), (0, 97, 0), abs_=True); m.esconder(N["terra_carrinho"]); _monte(m, x + 0.02, y - 0.52, 0.62, 0.34, 0.20, 5, 8); _monte(m, x - 0.62, y - 0.42, 0.22, 0.15, 0.07, 6); m.mover(N["enxada"], _z(-0.62, 4.02, 1.055), (180 - 87 + 5, 6, 60), abs_=True); _monte(m, -0.62, 4.02, 0.17, 0.14, 0.05, 9); _limpa(N, m, (x, y, 0.8), (-0.62, 4.02, 0.3))


def _torre(N, m, q=0):
    """Os cinco vasos da mureta, um em cima do outro no meio do quintal."""
    x, y = -0.52, 3.92; z = altura(x, y) - 0.004; e = 1.22
    for k, (v, alt) in enumerate(zip(N["vasos"], (0.215, 0.195, 0.205, 0.215, 0.195))):
        m.escala(v, (e, e, e)); m.mover(v, (x + (0, 0.022, -0.026, 0.020, -0.012)[k], y + (0, -0.012, 0.010, 0.014, -0.010)[k], z), ((0, 3, -4, 4, -3)[k], (0, -3, 2, -4, 3)[k], 0), abs_=True); z += alt * e * 0.90
        if k < 4: m.esconder(*_filhos_de(v, "planta_vaso"))
    _limpa(N, m, (x, y, 0.35))


def _corrente(N, m, q=0):
    """A corrente do cachorro esticada no ar, a coleira fechada em volta de nada, puxando para o meio do quintal."""
    a = N["corrente"].location.copy(); t = PI2 * q / 6; b = Vector((2.13 + 0.05 * math.sin(2 * t), 3.98 + 0.07 * math.sin(t), 0.60 + 0.045 * math.sin(3 * t + 0.6))); m.esconder(N["corrente"]); P = [a.lerp(b, k / 12) + Vector((0.012 * math.sin(k * 1.9 + 2 * t), 0, -0.075 * math.sin(math.pi * k / 12) + 0.014 * math.sin(k * 2.6 + 3 * t))) for k in range(13)]
    v, f = C._elos([tuple(p) for p in P], 0.078, 1.62); m.novo(malha("elos_no_ar", v, f, liso("ferro_claro", (0.30, 0.30, 0.29), 0.42, 0.35, brilho=0.6), True)); d = (b - a).normalized(); h = math.degrees(math.atan2(d.y, d.x)); co = N["coleira"]; m.escala(co, (1.55, 1.55, 1.9)); m.mover(co, tuple(b + d * 0.02), (96, 0, h + 90 - 20), abs_=True)
    rnd = random.Random(3); V, F = [], []
    for k in range(3):                                                                   # os riscos no chão, onde as patas escorregam
        for j in range(4): x, y = 2.02 + 0.30 * k + 0.045 * j, 3.80 + 0.13 * (k % 2) + 0.16 * k; L = rnd.uniform(0.30, 0.42); o = len(V); V += [(x - 0.012, y, altura(x, y) + 0.012), (x + 0.012, y, altura(x, y) + 0.012), (x + 0.20 * 0.5 + 0.010, y + L * 0.6, altura(x, y + L) + 0.012), (x + 0.20 * 0.5 - 0.010, y + L * 0.6, altura(x, y + L) + 0.012)]; F.append((o, o + 1, o + 2, o + 3))
    m.novo(malha("riscos_pata", V, F, liso("risco_terra", (0.030, 0.026, 0.022), 1.0), False)); _limpa(N, m, (2.2, 4.0, 0.7))


CABECAS = [(-1.12, 3.74, 0), (-0.52, 4.24, 1), (0.12, 3.62, 2)]


def _cabecas(N, m, q=0):
    """Três pessoas enterradas em pé até o pescoço, os olhos abertos, olhando para a câmera."""
    for x, y, v in CABECAS: _monte(m, x, y, 0.36, 0.32, 0.075, v + 4, furo=0.20); _gente(m, "jar_enterrados", x, y, v, dz=0.012, luz=0.40, expo=1.1, alto=0.14, esc=1.16); _limpa(N, m, (x, y, 0.45))


def _capa(pai, x, z, k, mat):
    """Capa de chuva pendurada pelos ombros, o capuz armado como se houvesse uma cabeça dentro."""
    g = vazio(x, 0, z, (4, -7, 3, 9, -5)[k % 5], "capa", pai); f0 = k * 1.9; pf = [(0.0, 0.070, 0.052), (-0.045, 0.200, 0.075), (-0.10, 0.262, 0.095), (-0.50, 0.268, 0.115), (-1.24, 0.345, 0.155)]

    def P(u, v):
        s = v * (len(pf) - 1); i = min(len(pf) - 2, int(s)); w = s - i; zz, a, b = [p + (q_ - p) * w for p, q_ in zip(pf[i], pf[i + 1])]; ab = rad(3 + 11 * v); an = -math.pi / 2 + ab + (PI2 - 2 * ab) * u; d = 0.13 * max(0, v - 0.25) * math.sin(an * 8 + f0) + 0.05 * max(0, v - 0.3) * math.sin(an * 13 + 2 * f0); return (a * (1 + d) * math.cos(an), b * (1 + 1.5 * d) * math.sin(an), zz + 0.020 * math.sin(an * 3 + f0) * v)
    grade("capa_corpo", 88, 30, P, mat, g, 0.006); bola(0.150, 0, 0.012, 0.085, mat, sx=0.86, sy=0.80, sz=1.12, pai=g); bola(0.118, 0, -0.050, 0.072, M("breu"), sx=0.80, sy=0.66, sz=1.08, pai=g)
    for s in (-1, 1): C._manga(g, [(s * 0.205, 0, -0.070, 0.070), (s * 0.290, -0.005, -0.25, 0.078), (s * 0.325, -0.015, -0.48, 0.072), (s * 0.335, -0.010, -0.70, 0.082)], mat, k + 1)
    return g


def _capas(N, m, q=0):
    """Um varal atravessa o quintal, com cinco capas pretas de chuva secando. Embaixo da última, a terra está molhada."""
    y = 6.52; g = vazio(0, y, 0, 0, "varal_capas"); m.novo(g); ma = madeira("vara_j", (0.24, 0.21, 0.17), (0.11, 0.095, 0.075), rugos=0.95); bo = liso("borracha_capa", (0.034, 0.035, 0.037), 0.34, brilho=0.8); pr = liso("pregador", (0.50, 0.42, 0.28), 0.8); xa, xb = -2.62, 2.86; zl = lambda x: 1.93 - 0.13 * (1 - ((x - (xa + xb) / 2) / ((xb - xa) / 2)) ** 2)
    for x in (xa, xb): z = altura(x, y); tubo([(x, 0, z - 0.2), (x + 0.02, 0, 1.0), (x - 0.01, 0, 1.96)], 0.036, ma, g, "estaca_varal", res=3)
    tubo([(xa + (xb - xa) * k / 14, 0, zl(xa + (xb - xa) * k / 14)) for k in range(15)], 0.007, pano("corda_j", (0.44, 0.38, 0.27), 0.8, 200, 0.3), g, "corda", res=2)
    for k, x in enumerate((-1.98, -1.06, -0.14, 1.02, 2.04)): _capa(g, x, zl(x) - 0.015, k, bo); [caixa(0.022, 0.030, 0.075, x + s * 0.165, 0, zl(x) - 0.045, pr, 0.002, pai=g) for s in (-1, 1)]
    _molhado(m, 2.06, y - 0.05, 0.46, 0.26, 5); _limpa(N, m, *[(x, y, 0.42) for x in (-2.6, -1.98, -1.06, -0.14, 1.02, 2.04, 2.86)])


# ── lote 2 ─────────────────────────────────────────────────────────
def _terra_sobe(N, m, q=0):
    """A terra do canteiro da frente estufa devagar, do tamanho de uma pessoa deitada de lado, e as couves escorregam."""
    g = N["canteiros"][0]; te = _filhos_de(g, "terra_canteiro"); m.esconder(*te); k = _suave(q); lh, ld = PLANTA["canteiro"]; mor = [(-0.60, 0.04, 0.155, 0.150, 0.30), (-0.24, 0.03, 0.270, 0.230, 0.44), (0.20, 0.05, 0.250, 0.200, 0.33), (0.56, -0.08, 0.200, 0.160, 0.36)]

    def h(x, y):
        a = sum(c * math.exp(-((x - px) / rx) ** 2 - ((y - py) / ry) ** 2) for px, py, rx, ry, c in mor); b = max(0.0, 1 - (abs(x) / (lh / 2 - 0.02)) ** 10) * max(0.0, 1 - (abs(y) / (ld / 2 - 0.02)) ** 8); return a * b

    def P(u, v):
        x, y = (u - 0.5) * (lh - 0.03), (v - 0.5) * (ld - 0.03); z = 0.086 + 0.055 * math.sin(math.pi * v) ** 0.6 * math.sin(math.pi * u) ** 0.3; e = h(x, y) * k; r1, r2 = noise.noise((x * 5.5, y * 5.5, 2.0)), noise.noise((x * 11, y * 11, 7.0)); fe = max(0.0, 1 - abs(r1) / 0.050) * 0.075 + max(0.0, 1 - abs(r2) / 0.055) * 0.030
        return (x, y, z + e + 0.022 * noise.noise((x * 17, y * 17, 1.0)) - fe * min(1, e / 0.16))
    m.novo(grade("terra_viva", 120, 62, P, _terra(), g, 0.0, False))
    for i, (c, dx, dy, gi) in enumerate(zip(N["couves"][:3], (-0.10, 0.06, 0.12), (-0.24, -0.30, -0.20), (46, 62, 38))): x, y = c.location.x + dx * k, c.location.y + dy * k; m.mover(c, (dx * k, dy * k, h(x, y) * k * 0.86), (gi * k, (-22, 10, 26)[i] * k, 0))


def _rede(N, m, q=0):
    """Dois homens de chapéu levam uma rede fechada pendurada numa vara, atravessando o quintal. A rede balança."""
    y = 6.36; xa, xb = 0.80, 2.88; f = [figura("jar_rede", x, y, altura(x, y), 90, v) for v, x in ((1, xa), (0, xb))]; m.novo(*f); [clareia(m, g, CAM, 0.20, 1.0, alvo=(g.location.x, y, 1.0)) for g in f]; zv = 1.535; yv = y + 0.17; g = vazio(0, yv, zv, 0, "vara_rede"); m.novo(g); mad = madeira("vara_rd", (0.34, 0.28, 0.20), (0.18, 0.145, 0.10), rugos=0.9)
    tubo([(xa - 0.34, 0, 0.006), ((xa + xb) / 2, 0, -0.020), (xb + 0.36, 0, 0.004)], 0.030, mad, g, "vara", res=4); r = vazio(0, 0, -0.03, 0, "rede", g); r.rotation_euler[0] = rad(q); x0, x1 = xa + 0.30, xb - 0.32; pn = pano("pano_rede", (0.46, 0.44, 0.38), 0.7, 90, 0.5); co = pano("corda_j", (0.44, 0.38, 0.27), 0.8, 200, 0.3)
    ei = lambda t: -0.16 - 0.60 * math.sin(math.pi * t) ** 0.62

    def P(u, t):
        a = PI2 * u; b = 0.035 + 0.200 * math.sin(math.pi * t) ** 0.75; c = 0.8 + 0.2 * math.sin(math.pi * t); corpo = 0.055 * math.exp(-((t - 0.24) / 0.07) ** 2) + 0.030 * math.exp(-((t - 0.46) / 0.12) ** 2) + 0.045 * math.exp(-((t - 0.83) / 0.05) ** 2); pr = 0.014 * math.sin(a * 9 + 6 * t) + 0.010 * math.sin(a * 17 - 9 * t); R = b + corpo * max(0, -math.sin(a)) + pr
        return (x0 + (x1 - x0) * t, R * c * math.cos(a), ei(t) + R * 1.12 * math.sin(a) + (0.05 if math.sin(a) > 0.9 else 0))
    grade("pano_rede", 60, 60, P, pn, r); [tubo([(x + s * 0.02, 0, 0.0), (x + d * 0.05, 0, -0.07), (x + d * 0.10, 0, -0.17)], 0.012, co, r, "punho_rede", res=3) for x, d in ((x0, 1), (x1, -1)) for s in (-1, 1)]; [tubo([(x + 0.030 * math.cos(a), 0.036 * math.sin(a), 0.036 * math.cos(a) + 0.03) for a in [PI2 * k / 10 for k in range(10)]], 0.011, co, r, "no_rede", True, 2) for x in (x0, x1)]
    for t in (0.36, 0.62): tubo([(x0 + (x1 - x0) * t + 0.010 * math.sin(a * 3), (0.262 + 0.012) * 0.98 * math.cos(a), ei(t) + 0.290 * math.sin(a)) for a in [PI2 * k / 22 for k in range(22)]], 0.0085, co, r, "amarra_rede", True, 2)


def _afundou(N, m, q=0):
    """A casinha afundou até a altura do coração, torta, com a terra levantada em volta."""
    x, y = CASINHA; m.mover(N["casinha"], (0.05, -0.12, -0.74), (6, -10, 0)); _monte(m, x + 0.02, y - 0.10, 1.26, 1.18, 0.20, 14, -9, furo=0.70); [_monte(m, x + a, y + b, 0.26, 0.18, 0.12, k + 3) for k, (a, b) in enumerate(((-1.05, -0.95), (0.55, -1.32), (-0.30, -1.42)))]


def _urubu(x, y, z, rz, abre=False, vira=0, pai=None):
    """Urubu pousado: corpo preto encurvado, pescoço e cabeça sem pena, bico de gancho. abre = as asas estendidas."""
    g = vazio(x, y, z, rz, "urubu", pai); c = vazio(0, 0, 0, 90, "corpo_u", g); pe = pano("pena_ab", (0.036, 0.034, 0.033), 0.8, 45, 0.15) if abre else pano("pena_u", (0.021, 0.020, 0.020), 0.8, 45, 0.15); pl = liso("pele_u", (0.27, 0.25, 0.235), 0.75); bi = liso("bico_u", (0.42, 0.39, 0.32), 0.5); pt = liso("pata_u", (0.21, 0.20, 0.18), 0.7)
    C._corpo(c, [(0.170, 0.110, 0.012, 0.020), (0.130, 0.190, 0.055, 0.062), (0.070, 0.265, 0.096, 0.098), (0.010, 0.360, 0.106, 0.112), (-0.040, 0.450, 0.086, 0.100), (-0.078, 0.505, 0.044, 0.054)], pe, 18, "corpo_p"); cb = vazio(-0.070, 0, 0.500, vira, "cabeca_u", c); C._corpo(cb, [(0.004, -0.010, 0.036, 0.038), (-0.040, 0.034, 0.029, 0.029), (-0.066, 0.074, 0.030, 0.028), (-0.088, 0.102, 0.037, 0.033), (-0.122, 0.108, 0.026, 0.024), (-0.148, 0.099, 0.012, 0.012)], pl, 14, "pescoco_u")
    torno([(0.014, 0), (0.010, 0.030), (0.003, 0.054)], -0.140, 0, 0.100, bi, 10, cb, ry=-112); [bola(0.0075, -0.098, s * 0.031, 0.114, M("breu"), pai=cb, seg=8) for s in (-1, 1)]; bola(0.060, -0.072, 0, 0.500, pe, sx=0.8, sy=1.15, sz=0.55, pai=c, seg=14)
    if abre:
        pa = pano("pena_asa", (0.050, 0.048, 0.046), 0.85, 30, 0.2)

        def pena(y0, z0, an, L_, w, s, fx):
            """Uma pena comprida de ponta redonda, aberta a partir do braço."""
            ca, sa = math.cos(rad(an)), math.sin(rad(an)); malha("pena_u", [(fx + 0.03 * t * t, s * (y0 + t * L_ * ca - k * w * sa), z0 + t * L_ * sa + k * w * ca) for t, k in ((0, -0.30), (0.25, -0.44), (0.75, -0.50), (0.94, -0.32), (1.0, 0.0), (0.94, 0.32), (0.75, 0.50), (0.25, 0.44), (0, 0.30))], [tuple(range(9))], pa, False, c).modifiers.new("e", "SOLIDIFY").thickness = 0.006
        for s in (-1, 1):
            malha("asa_u", [(0.012, s * a, b) for a, b in ((0.04, 0.30), (0.05, 0.45), (0.15, 0.53), (0.28, 0.585), (0.38, 0.57), (0.40, 0.51), (0.33, 0.41), (0.19, 0.33))], [tuple(range(8))], pa, False, c).modifiers.new("e", "SOLIDIFY").thickness = 0.022
            for i, (an, L_) in enumerate(((26, 0.41), (10, 0.46), (-6, 0.48), (-22, 0.46), (-38, 0.42), (-54, 0.37))): pena(0.365 - 0.010 * i, 0.545 - 0.014 * i, an, L_, 0.050, s, 0.014 + 0.006 * i)
            for i in range(7): pena(0.345 - 0.045 * i, 0.50 - 0.020 * i, -70 - 4 * i, 0.330 - 0.012 * i, 0.058, s, 0.030 + 0.005 * (i % 2))
    else: [bola(0.178, 0.046, s * 0.096, 0.325, pe, sx=0.60, sy=0.25, sz=1.06, pai=c, seg=16).__setattr__("rotation_euler", (rad(s * 4), rad(-22), 0)) for s in (-1, 1)]
    malha("rabo_u", [(0.11, -0.045, 0.20), (0.11, 0.045, 0.20), (0.205, 0.060, 0.035), (0.205, -0.060, 0.035)], [(0, 1, 2, 3)], pe, False, c).modifiers.new("e", "SOLIDIFY").thickness = 0.014
    [bola(0.058, 0.004, s * 0.052, 0.185, pe, sx=0.95, sy=0.80, sz=1.75, pai=c, seg=12) for s in (-1, 1)]
    for s in (-1, 1): tubo([(0.01, s * 0.050, 0.22), (-0.004, s * 0.050, 0.10), (0.0, s * 0.050, 0.008)], 0.0105, pt, c, "pata", res=2); [tubo([(0, s * 0.050, 0.010), (-0.050, s * 0.050 + d, 0.006)], 0.007, pt, c, "dedo", res=1) for d in (-0.022, 0, 0.022)]
    return g


def _urubus(N, m, q=0):
    """Sete urubus em volta do espantalho: nos braços, no chapéu, de asa aberta, e em fila na beira dos canteiros. Todos olham para a câmera."""
    e = N["espantalho"]; [m.novo(_urubu(a, 0.0, b, 24 + r, ab, r2, e)) for a, b, r, ab, r2 in ((-0.80, 1.470, 6, False, 14), (-0.44, 1.485, -8, False, -10), (0.02, 1.965, 0, True, 0))]
    for x, y, dz, r in ((-0.62, 4.80, 0.19, 10), (0.62, 4.80, 0.19, -12), (1.34, 4.79, 0.19, 8), (0.02, 4.42, 0.0, 0)): m.novo(_urubu(x, y, altura(x, y) + dz, olha_camera(CAM, x, y) + r, False, r * 1.4))


def _cobra(N, m, q=0):
    """Uma cobra grossa atravessa o quintal inteiro: sai de baixo do tanque e some atrás dos vasos, e não acaba de passar. Não se vê a cabeça nem o rabo."""
    K = [(-2.75, 4.86), (-2.36, 4.52), (-1.86, 4.42), (-1.10, 4.30), (-0.40, 4.16), (0.20, 4.28), (0.95, 4.44), (1.62, 4.40), (2.05, 4.02), (2.16, 3.50), (2.20, 3.18)]; pt = []
    for i in range(len(K) - 1):
        a, b, c, d = [Vector((*K[max(0, min(len(K) - 1, i + j))], 0)) for j in (-1, 0, 1, 2)]
        for j in range(24): t = j / 24; pt.append((b * 2 + (c - a) * t + (a * 2 - b * 5 + c * 4 - d) * t * t + (b * 3 - a - c * 3 + d) * t ** 3) * 0.5)
    L = [0.0]
    for a, b in zip(pt, pt[1:]): L.append(L[-1] + (b - a).length)
    lam, fa = 1.05, q / 6; n, na = 300, 14; V, F = [], []; i = 0; Q = []
    for k in range(n + 1):
        s = L[-1] * k / n
        while i < len(L) - 2 and L[i + 1] < s: i += 1
        t = (s - L[i]) / max(1e-6, L[i + 1] - L[i]); p = pt[i].lerp(pt[i + 1], t); d = (pt[i + 1] - pt[i]).normalized(); am = 0.115 * math.sin(math.pi * min(1, max(0, (s - 0.35) / 1.0)) * 0.5) * math.sin(math.pi * min(1, max(0, (L[-1] - 0.75 - s) / 1.0)) * 0.5); p = p + Vector((-d.y, d.x, 0)) * am * math.sin(PI2 * (s / lam - fa)); Q.append((p, s))
    for k, (p, s) in enumerate(Q):
        d = (Q[min(n, k + 1)][0] - Q[max(0, k - 1)][0]).normalized(); lado = Vector((-d.y, d.x, 0)); R = 0.066
        for j in range(na): a = PI2 * j / na; o = p + lado * (R * 1.12 * math.cos(a)); V.append((o.x, o.y, altura(p.x, p.y) + R * 0.82 + R * 0.92 * math.sin(a)))
    es, cl = liso("cobra_e", (0.030, 0.027, 0.022), 0.30, brilho=0.7), liso("cobra_c", (0.34, 0.31, 0.24), 0.34, brilho=0.6)
    for k in range(n):
        ba = ((Q[k][1] / lam - fa) * 4) % 1.0
        for j in range(na): F.append(((k * na + j, k * na + (j + 1) % na, (k + 1) * na + (j + 1) % na, (k + 1) * na + j), ba < 0.30 + 0.16 * math.sin(PI2 * j / na)))
    m.novo(malha("cobra", V, [f for f, c in F if not c], es, True), malha("cobra_faixa", V, [f for f, c in F if c], cl, True)); _limpa(N, m, *[(p.x, p.y, 0.22) for p, s in Q[::14]])


def _lanternas(N, m, q=0):
    """Seis lampiões acesos andam atrás da cerca, em fila, altos demais para estarem na mão de alguém. A luz passa pelas frestas."""
    g = vazio(0, 0, 0, 0, "luzes_mata"); m.novo(g); lm = luz_mat("lampiao_mata", 34, (1.0, 0.80, 0.52)); fe = M("ferro"); t = (q - 2.5) / 2.5
    for k in range(6):
        x = -4.35 + 1.31 * k + 0.12 * math.sin(k * 2.2) + 0.40 * t; y = 13.0 + 0.30 * math.sin(k * 1.7); z = 2.02 + 0.16 * math.sin(k * 2.9) + 0.045 * math.sin(2.2 * t + k * 1.3); v = vazio(x, y, z, 0, "lampiao", g); b = bola(0.075, 0, 0, 0, lm, sz=1.35, pai=v, seg=16); b.lightgroup = "out"; b.visible_shadow = b.visible_diffuse = b.visible_glossy = False; torno([(0.100, 0.115), (0.050, 0.165), (0.014, 0.190)], 0, 0, 0, fe, 16, v); torno([(0.080, -0.150), (0.086, -0.115), (0.050, -0.100)], 0, 0, 0, fe, 16, v); tubo([(-0.090, 0, 0.12), (-0.075, 0, 0.26), (0, 0, 0.32), (0.075, 0, 0.26), (0.090, 0, 0.12)], 0.006, fe, v, "alca", res=4); p = ponto(0, -0.16, 0.0, 46, "out", 0.05, (1.0, 0.78, 0.50)); p.parent = v


MOCA = [(0, -0.64), (0, -0.50), (0, -0.37), (0, -0.23), (1, 0.0), (2, 0.0), (3, 0.0), (4, 0.0)]      # pose e quanto falta subir, quadro a quadro


def _moca(N, m, q=0):
    """Do tanque cheio sobe uma cabeça de cabelo molhado; depois os ombros; as mãos agarram a beira e ela ergue o rosto, de boca aberta."""
    t = N["tanque"]; m.mover(N["agua_tanque"], (0, 0, 0.120)); v, dz = MOCA[round(q * 7)]; f = figura("jar_moca", 0.300, -0.060, 0.900 + dz / 0.9, 15, v, t); f.scale = (1.14,) * 3; m.novo(f); _afoga(f, altura(*TANQUE) + 0.480); clareia(m, f, CAM, 0.26, 1.0, alvo=(-2.96, 4.44, 1.05))


def _cao_gente(N, m, q=0):
    """Alguém sai de dentro da casinha do cachorro, de bruços, arrastando-se pelos braços."""
    m.esconder(N["corrente"], N["coleira"]); x, y = 3.36, 4.82; _gente(m, "debaixo", x, y, 0, -30, luz=0.30, expo=1.2, alto=0.35); _limpa(N, m, (x, y, 0.8), (2.9, 4.2, 0.5))


def _desce(N, m, q=0):
    """Um homem desce a frente da casinha de cabeça para baixo, colado na tábua, o rosto virado para trás."""
    g = N["casinha"]; f = figura("jar_desce", 0.03, -0.66, 1.42, 0, 0, g); f.rotation_euler = (rad(94), 0, rad(4)); m.novo(f); clareia(m, f, CAM, 0.45, 1.0, alvo=(2.85, 9.6, 1.4))


def _poleiro(N, m, q=0):
    """Três pessoas agachadas no telhado do galinheiro, em fila, feito galinha no poleiro. Embaixo, as três galinhas acordadas."""
    g = N["galinheiro"]
    for v, (x, r) in enumerate(((-0.80, 12), (-0.02, -4), (0.76, 9))): X, Y = 4.60 + x, 7.60; f = figura("jar_poleiro", x, -0.50, 1.775, olha_camera(CAM, X, Y) + 5 + r, v, g); f.scale = (0.98,) * 3; m.novo(f); clareia(m, f, CAM, 0.34, 1.0, alvo=(X, Y, 2.25))


def _corpo_carrinho(N, m, q=0):
    """Um homem morto largado de costas no carrinho de mão: a cabeça pende de ponta-cabeça por cima da roda, de boca aberta, virada para a câmera; um braço quase toca o chão."""
    g = N["carrinho"]; m.mover(N["enxada"], _z(-0.05, 4.46, 0.030), (0.6, 0, -8), abs_=True); f = figura("jar_jogado", 0, 0, 0.600, 180, 0, g); f.scale = (1 / 0.86,) * 3; m.novo(f); clareia(m, f, CAM, 0.30, 1.0, alvo=(0.55, 3.75, 0.6)); _limpa(N, m, (0.2, 3.7, 0.55))


def _gigante(N, m, q=0):
    """Um rosto do tamanho do portão olha por cima da cerca do fundo; oito dedos seguram as tábuas."""
    x, y = 0.72, 14.15; f = figura("jar_enterrados", x, y, 0.72, olha_camera(CAM, x, y), 3); f.scale = (11.5,) * 3; m.novo(f); clareia(m, f, CAM, 0.34, 1.0, alvo=(x, y, 2.9)); pl = liso("dedo_gig", (0.40, 0.38, 0.35), 0.6); un = liso("unha_gig", (0.55, 0.52, 0.45), 0.4); g = vazio(0, 0, 0, 0, "dedos_gig"); m.novo(g)
    for s in (-1, 1):
        for k in range(4): a = x + s * (1.36 + 0.215 * k); c = 0.30 - 0.03 * abs(k - 1.3); tubo([(a, 12.34, 1.62), (a, 12.18, 1.84), (a, 11.98, 1.86), (a + 0.01, 11.885, 1.80 - c * 0.5), (a + 0.01, 11.875, 1.80 - c)], 0.082, pl, g, "dedo_g", res=6); bola(0.062, a + 0.01, 11.80, 1.83 - c, un, sx=0.95, sy=0.35, sz=1.25, pai=g, seg=12)


def _cava(N, m, q=0):
    """Um homem abre uma cova no meio do quintal. No alto de cada pá, ele olha para a câmera."""
    x, y = 0.06, 4.20; _gente(m, "jar_cava", x, y, int(q), -96, luz=0.35, alto=1.0); _monte(m, -0.92, 4.14, 0.74, 0.44, 0.17, 6, furo=0.60); _monte(m, -0.62, 3.40, 0.52, 0.26, 0.26, 15); _limpa(N, m, (-0.9, 4.1, 0.9), (x, y, 0.4), (-0.6, 3.4, 0.6))


def _tabuas(N, m, q=0):
    """Olavo leva no ombro as tábuas que arrancou da cerca; no fundo ficou o buraco para o mato."""
    x, y = -0.62, 4.10; _gente(m, "jar_tabuas", x, y, 0, 74, luz=0.32, alto=1.1); _limpa(N, m, (x, y, 0.5)); m.novo(plano(0.88, 1.70, 1.52, 11.90, 0.90, M("breu"), 90, 0, None, "vao_cerca")); g = vazio(0, 0, 0, 0, "travessas"); m.novo(g); tabuas("travessa", [T(1.02, 11.885, z, 0.085, 0.030, 1.0, 12, (0, 90, 0), v0=0.3) for z in (0.42, 1.30)], g)


def _rosa(N, m, q=0):
    """Rosa, de costas, de lenço branco na cabeça, lava panos no tanque."""
    x, y = -2.66, 4.02; f = _gente(m, "rosa_costas", x, y, 0, -150, luz=0.42, alto=1.1); _limpa(N, m, (x, y, 0.5)); m.mover(N["agua_tanque"], (0, 0, 0.13)); pn = pano("pano_rosa", (0.62, 0.60, 0.55), 0.5, 140, 0.35); g = vazio(-1.64, 4.40, altura(-1.64, 4.40), 24, "bacia_rosa"); m.novo(g); torno([(0.001, 0.012), (0.20, 0.012), (0.27, 0.15), (0.285, 0.155), (0.262, 0.15), (0.195, 0.022), (0.001, 0.020)], 0, 0, 0, C.aluminio(), 34, g); grade("trouxa", 34, 22, lambda u, v: (lambda a, r: (r * 1.05 * math.cos(a), r * math.sin(a), 0.10 + 0.17 * max(0, 1 - (r / 0.24) ** 2) ** 0.6 + 0.045 * noise.noise((math.cos(a) * r * 14, math.sin(a) * r * 14, 3.0))))(PI2 * u, 0.235 * v), pn, g)
    bpy.context.view_layer.update(); W = [np.array([o.matrix_world @ v.co for v in o.data.vertices], float).reshape(-1, 3) for o in _todos(f) if o.type == "MESH" and not o.hide_render and len(o.data.vertices)]; W = np.concatenate(W); zt = float(W[:, 2].max()); K = W[W[:, 2] > zt - 0.17]; cx, cy = (K[:, 0].min() + K[:, 0].max()) / 2, (K[:, 1].min() + K[:, 1].max()) / 2; h = vazio(float(cx), float(cy), zt - 0.118, -150, "lenco_rosa"); h.rotation_euler[0] = rad(10); m.novo(h); le = pano("lenco_rosa", (0.66, 0.64, 0.58), 0.4, 140, 0.25)

    def P(u, v): a = PI2 * u; c, s = math.cos(a), math.sin(a); t = rad((93 + 33 * c) * v); k = 1 + 0.035 * v * math.sin(a * 9) + 0.02 * v * math.sin(a * 4 + 1); return (0.101 * k * math.sin(t) * s, (0.140 if c > 0 else 0.118) * k * math.sin(t) * c, 0.134 * math.cos(t))
    grade("lenco", 60, 18, P, le, h, 0.003); bola(0.024, 0, 0.124, -0.082, le, sx=1.3, sy=0.8, pai=h, seg=12); [malha("ponta_len", [(s * 0.004, 0.128, -0.080), (s * 0.026, 0.126, -0.085), (s * 0.080, 0.138, -0.225), (s * 0.018, 0.145, -0.205)], [(0, 1, 2, 3)], le, False, h).modifiers.new("e", "SOLIDIFY").__setattr__("thickness", 0.004) for s in (-1, 1)]


# ── lote 3 ─────────────────────────────────────────────────────────
def _estaca_vazia(m):
    """Onde ficava o espantalho: só a cruz de pau, com uns fiapos."""
    x, y = ESPANTALHO; g = vazio(x, y, altura(x, y), -24, "cruz_vazia"); m.novo(g); mad = madeira("estaca_j", (0.27, 0.22, 0.16), (0.12, 0.095, 0.070), rugos=0.95); tubo([(0.01, 0, -0.30), (0.0, 0.01, 0.35), (0.012, 0, 0.95), (0, 0.01, 1.66)], 0.036, mad, g, "estaca", res=4); tubo([(0.62, 0.035, 1.36), (0.0, 0.040, 1.42), (-0.86, 0.030, 1.46)], 0.024, mad, g, "travessa", res=3); palhas(g, 0, 0, 1.42, (0, -0.2, -1), 26, 0.20, 0.6, 5); palhas(g, 0.1, -0.05, 0.02, (0, 0, 0.1), 40, 0.22, 1.0, 6)


def _esp_treze(N, m, q=0):
    """O espantalho está vestido de vigia: boné, colete com o número 13 e uma lanterna acesa amarrada na mão de palha."""
    m.esconder(N["esp_chapeu"]); c = N["esp_cabeca"]; az = pano("bone_13", (0.034, 0.036, 0.044), 0.5, 120, 0.2); b = vazio(0, 0.006, 0.262, 0, "bone", c); b.rotation_euler = (rad(-8), rad(5), 0); m.novo(b); torno([(0.166, 0.0), (0.168, 0.030), (0.160, 0.080), (0.128, 0.125), (0.070, 0.150), (0.001, 0.156)], 0, 0, 0, az, 36, b)
    grade("aba_bone", 24, 8, lambda u, v: (lambda a, r: (r * math.sin(a), -r * math.cos(a), 0.010 - 0.030 * v - 0.030 * math.sin(a) ** 2 * 1.3))(rad(-62 + 124 * u), 0.158 + 0.115 * v * math.cos(rad(-62 + 124 * u)) ** 0.5), az, b, 0.006); t = N["esp_tronco"]; mt = foto_mat("colete_13", r7("colete"), None, "UV", "FLAT", 1.0, 0.8)
    co = vazio(0, 0, 0, 0, "colete", t); m.novo(co); grade("colete_f", 30, 26, lambda u, v: (lambda a, z: ((0.262 - 0.030 * math.sin(math.pi * (1 - v))) * math.sin(a), -(0.186 - 0.018 * math.sin(math.pi * (1 - v))) * math.cos(a) ** 0.8, z))(rad(-74 + 148 * u), -0.56 + 0.51 * v), mt, co, 0.006); li = pano("alca_13", (0.040, 0.042, 0.050), 0.5, 120, 0.2)
    for s in (-1, 1): tubo([(s * 0.150, -0.155, -0.06), (s * 0.130, -0.085, 0.012), (s * 0.125, 0.06, 0.010)], 0.024, li, co, "alca", res=4)
    a = N["esp_antebraco_e"]; ln = vazio(0.01, -0.045, -0.47, 0, "lanterna13", a); ln.rotation_euler[0] = rad(-20); m.novo(ln); torno([(0.0225, 0), (0.0225, 0.150), (0.034, 0.185), (0.034, 0.215), (0.029, 0.215)], 0, 0, 0, liso("lanterna_c", (0.055, 0.055, 0.060), 0.35, 0.3, brilho=0.6), 20, ln, rx=90); d = bola(0.030, 0, -0.212, 0, luz_mat("lente_13", 22, (1.0, 0.95, 0.85)), sy=0.35, pai=ln, seg=16); d.lightgroup = "lamp"; d.visible_shadow = False; m.novo(foco(-0.02, 5.72, 0.98, 60, (-0.45, 3.2, 0.0), 40, "lamp", 0.03, (1, 0.95, 0.85), 0.5))


def _mesa(N, m, q=0):
    """Uma mesa posta no meio do quintal, a vela acesa, uma couve no prato. Sentado atrás dela, o espantalho; na horta, só a cruz de pau."""
    x, y = -0.60, 3.76; g = vazio(x, y, altura(x, y), -4, "mesa_posta"); m.novo(g); to = pano("toalha_j", (0.44, 0.43, 0.39), 0.5, 120, 0.35); A, B = 0.56, 0.33

    def P(u, v):
        a = PI2 * u; c, s = math.cos(a), math.sin(a); r = ((abs(c) / A) ** 10 + (abs(s) / B) ** 10) ** -0.1; k = max(0.0, (v - 0.34) / 0.66); w = min(1, v / 0.34); o = (0.012 + 0.055 * k * (1 + 0.9 * math.sin(a * 15 + 1))) * (k > 0); return (c * (r * w + o), s * (r * w + o), 0.752 - 0.715 * k - 0.004 * (k > 0))
    grade("toalha", 150, 26, P, to, g, 0.003); C.prato(-0.02, -0.12, 0.756, 0.135, g); o = bpy.data.objects.new("folhas_couve", N["couves"][0].children[0].data); bpy.context.scene.collection.objects.link(o); o.parent = g; o.location = (-0.02, -0.12, 0.775); o.scale = (0.42,) * 3; vela(-0.36, 0.02, 0.17, 0.021, 0.756, True, g, "lamp", 5.0, 2); C.garrafa(0.36, 0.05, 0.756, 0.27, (0.03, 0.05, 0.025), g)
    fe = liso("talher_j", (0.55, 0.55, 0.54), 0.25, 0.5, brilho=0.8); [caixa(0.016, 0.20, 0.004, s * 0.185 - 0.02, -0.13, 0.757, fe, 0.001, pai=g) for s in (-1, 1)]; e = N["espantalho"]; ex, ey = x + 0.02, y + 0.56; m.mover(e, _z(ex, ey, -0.20), (0, 0, olha_camera(CAM, ex, ey) + 24), abs_=True); m.esconder(N["esp_estaca"]); m.mover(N["esp_braco_d"], (0, 0, 0), (0, -34, 46)); m.mover(N["esp_braco_e"], (0, 0, 0), (0, 34, -42)); m.mover(N["esp_cabeca"], (0, 0, 0), (-16, 14, -8)); _estaca_vazia(m); _limpa(N, m, (x, y, 0.75), (ex, ey, 0.4))


def _chama_mat(k):
    """A folha de fogo do quadro k: só luz, com a beira transparente."""
    import base
    nome = "chama_j%d" % k
    if nome in base._mats: return base._mats[nome]
    t = bpy.data.materials.new(nome); t.use_nodes = True; nt = t.node_tree; n = nt.nodes; n.clear(); o = n.new("ShaderNodeOutputMaterial"); i = n.new("ShaderNodeTexImage"); i.image = imagem(r7("fogo_%d" % k)); i.extension = "CLIP"; e = n.new("ShaderNodeEmission"); e.inputs["Strength"].default_value = 5.5; tr = n.new("ShaderNodeBsdfTransparent"); mx = n.new("ShaderNodeMixShader")
    nt.links.new(i.outputs["Color"], e.inputs["Color"]); nt.links.new(i.outputs["Alpha"], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(e.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], o.inputs[0]); base._mats[nome] = t; return t


def _fogo(N, m, q=0):
    """A cadeira de balanço da sala queima no meio do quintal, e balança. O fogo sobe por trás dela: a cadeira se recorta escura na claridade."""
    x, y = -0.56, 3.98; k = int(q); g = vazio(x, y, altura(x, y), olha_camera(CAM, x, y) + 26, "cadeira_fogo"); m.novo(g); b = vazio(0, 0, 0, 0, "balanca", g); b.rotation_euler[0] = rad(7 * math.sin(PI2 * k / 6)); modelo("Rockingchair_01", 0, 0, 0, 0, alt=1.12, pai=b, tom=0.35); f = vazio(x, y - 0.03, altura(x, y) + 0.05, olha_camera(CAM, x, y), "chamas"); m.novo(f)
    for j, (dx, dy, w, h, z) in enumerate(((0.02, 0.50, 1.12, 1.72, 0.0), (-0.16, 0.40, 0.80, 1.28, 0.0), (0.06, 0.16, 0.46, 0.62, 0.92), (0.25, -0.30, 0.26, 0.38, 0.10), (-0.27, -0.24, 0.22, 0.32, 0.08))): o = grade("chama", 1, 1, lambda u, v: (dx + (u - 0.5) * w * (-1 if j % 2 else 1), dy, z + h * v), _chama_mat((k + 2 * j) % 6), f); o.lightgroup = "out"; o.visible_shadow = False
    m.novo(ponto(x, y + 0.46, 0.80, (84, 106, 76, 98, 114, 80)[k], "out", 0.22, (1.0, 0.62, 0.30))); _molhado(m, x, y, 0.62, 0.50, 8, liso("cinza_chao", (0.030, 0.028, 0.026), 1.0)); _limpa(N, m, (x, y, 0.8))


def _escada(N, m, q=0):
    """Uma escada de pau em pé no meio do quintal, sem encosto, que sobe até sair da imagem."""
    x, y = -0.60, 4.06; g = vazio(x, y, altura(x, y) - 0.05, olha_camera(CAM, x, y) - 9, "escada_alta"); g.rotation_euler[0] = rad(-1.6); m.novo(g); md = madeira("escada_j", (0.42, 0.35, 0.25), (0.25, 0.20, 0.14), rugos=0.85)
    for s in (-1, 1): caixa(0.040, 0.070, 9.0, s * 0.235, 0, 0, md, 0.006, pai=g)
    for k in range(28): cil(0.0185, 0.47, 0, 0, 0.30 + 0.31 * k, md, "X", 12, pai=g)
    _monte(m, x - 0.23, y, 0.15, 0.13, 0.05, 4); _monte(m, x + 0.23, y, 0.15, 0.13, 0.05, 6); _limpa(N, m, (x, y, 0.5))


def _cadeiras(N, m, q=0):
    """Quatro cadeiras da casa em fila no quintal, viradas para a casa. Numa delas, o chapéu do espantalho."""
    for k, (n, x) in enumerate((("WoodenChair_01", -1.36), ("painted_wooden_chair_02", -0.80), ("dining_chair_02", -0.24), ("painted_wooden_chair_02", 0.30))): y = 4.18 + 0.03 * math.sin(k * 3.0); g = vazio(x, y, altura(x, y), olha_camera(CAM, x, y) + (4, -5, 3, -4)[k], "cadeira_q"); modelo(n, 0, 0, 0, 0, alt=(0.90, 0.95, 1.0, 0.95)[k], pai=g, tom=(0.9, 1.1, 0.9, 0.7)[k]); m.novo(g)
    h = N["esp_chapeu"]; m.escala(h, (1.0, 1.0, 1.0)); m.mover(h, (0, 0, 0)); bpy.context.view_layer.update(); q_ = vazio(-0.80, 4.16, altura(-0.8, 4.18) + 0.485, 20, "chapeu_cad"); m.novo(q_); [(_c := bpy.data.objects.new(o.name, o.data), bpy.context.scene.collection.objects.link(_c), setattr(_c, "parent", q_), setattr(_c, "location", o.location), setattr(_c, "rotation_euler", o.rotation_euler)) for o in h.children]; m.esconder(h); _limpa(N, m, *[(x, 4.2, 0.45) for x in (-1.36, -0.8, -0.24, 0.3)])


def _escrito(N, m, q=0):
    """No chão, em cal, letra de criança: ELA TÁ NO TELHADO."""
    mt = foto_mat("cal_escrito", r7("escrito"), None, "UV", "FLAT", 1.0, 0.9, alfa="canal"); o = grade("cal_chao", 60, 40, lambda u, v: (lambda x, y: (x, y, altura(x, y) + 0.012))(-1.62 + 2.02 * u + 0.10 * (v - 0.5), 3.30 + 1.34 * v), mt); o.visible_shadow = False; m.novo(o); _limpa(N, m, (-1.2, 3.9, 0.75), (-0.2, 3.9, 0.75))


def _cruz_treze(N, m, q=0):
    """Uma cruz nova, grande, com o número 13, e a cova aberta na frente dela."""
    x, y = -0.56, 4.44; g = C.cruz_j(x, y, 1.20, 5, (-3, 4), 9, 21); m.novo(g); _monte(m, x + 0.02, y - 0.72, 0.52, 0.56, 0.20, 11, furo=0.66); _monte(m, x + 0.74, y - 0.55, 0.30, 0.36, 0.24, 12); p = vazio(-0.012, -0.052, 0.800, 0, "placa13", g); caixa(0.36, 0.022, 0.25, 0, 0, -0.125, mad_tabua(1.5), 0.004, pai=p); mt = foto_mat("treze_j", r7("treze"), None, "UV", "FLAT", 1.0, 0.9, alfa="canal"); grade("num13", 1, 1, lambda u, v: ((u - 0.5) * 0.30, -0.0135, -0.115 + 0.23 * v), mt, p); _limpa(N, m, (x, y, 0.5), (x, y - 0.7, 0.75), (x + 0.7, y - 0.5, 0.4))


SAI = [(-0.78, 4.10, -108, 0), (-2.44, 7.10, 180, 0), (-2.60, 11.20, 176, 1)]


def _mala(N, m, q=0):
    """Célia vai embora com a mala: no meio do quintal, na trilha, no portãozinho aberto, onde ela vira o rosto."""
    x, y, r, v = SAI[int(q)]; f = _gente(m, "jar_celia", x, y, v, r, luz=(0.32, 0.45, 0.70)[int(q)], alto=1.1); sa = pano("saia_celia", (0.088, 0.083, 0.080), 0.6, 120, 0.25)
    for o in _todos(f):
        if o.name.startswith("traje_baixo"): o.data.materials[0] = sa   # a saia clara da figura se confundia com a pele
    _limpa(N, m, (x, y, 0.4)); m.mover(N["portao"], (0, 0, 0), (0, 0, 74)) if int(q) else None


def _chuva(N, m, q=0):
    """Um homem parado embaixo de um guarda-chuva preto. Não chove no quintal: só chove embaixo do guarda-chuva."""
    x, y = -0.58, 4.02; rz = olha_camera(CAM, x, y); _gente(m, "jar_chuva", x, y, 0, rz, luz=0.40, alto=1.1); g = vazio(x, y, altura(x, y), rz, "chuva_dentro"); m.novo(g); rnd = random.Random(40 + int(q)); ja = _jorro()
    for k in range(120): a, r, z, L = rnd.uniform(0, PI2), 0.50 * math.sqrt(rnd.random()), rnd.uniform(0.05, 1.72), rnd.uniform(0.09, 0.17); px, py = -0.10 + r * math.cos(a), -0.13 + r * math.sin(a); tubo([(px, py, z), (px + 0.003, py, z + L)], 0.0034, ja, g, "gota", res=1)
    for k in range(26): a, r = rnd.uniform(0, PI2), 0.52 * math.sqrt(rnd.random()); px, py = -0.10 + r * math.cos(a), -0.13 + r * math.sin(a); torno([(0.030, 0.012), (0.034, 0.016), (0.036, 0.012)], px, py, 0.004, ja, 12, g)
    _molhado(m, x - 0.05, y - 0.12, 0.66, 0.56, 9); _limpa(N, m, (x, y, 0.75))


def _pregado(N, m, q=0):
    """O portãozinho do fundo pregado com cinco tábuas claras, pelo lado de dentro."""
    g = vazio(0, 0, 0, 0, "tabuas_portao"); m.novo(g); rnd = random.Random(5); L = [T(-3.42, 11.86 - 0.012 * k, z, 0.165, 0.026, 1.64, (2, 5, 7, 2, 5)[k], (0, 90 + a, 0), v0=0.3) for k, (z, a) in enumerate(((0.30, -7), (0.62, 5), (0.92, -4), (1.20, 8), (0.52, -26)))]; tabuas("pregadas", L, g, mad_tabua(1.9))


def _banco_vira(N, m, q=0):
    """O banco da árvore está no meio do quintal, de frente para a câmera."""
    b = N["banco"]; x, y = -0.60, 4.05; m.mover(b, _z(x, y), (0, 0, olha_camera(CAM, x, y) - math.degrees(b.rotation_euler[2]) + 3), abs_=True); _limpa(N, m, (x, y, 0.75))


def _panos_chao(pts, mat, pai, sem, alt=0.035, n=(26, 18), nome="roupa_ch"):
    """Peça de roupa estendida no chão: um quadrilátero de pano com pregas, mais grosso no meio."""
    a, b, c, d = [Vector((*p, 0)) for p in pts]

    def P(u, v): p = a.lerp(b, u).lerp(d.lerp(c, u), v); w = (math.sin(math.pi * u) * math.sin(math.pi * v)) ** 0.35; return (p.x + 0.010 * noise.noise((u * 5, v * 5, sem)), p.y + 0.010 * noise.noise((u * 5, v * 5, sem + 9)), altura(p.x, p.y) + 0.006 + w * (alt + 0.020 * noise.noise((p.x * 11, p.y * 11, sem)) + 0.012 * math.sin(p.x * 34 + p.y * 21 + sem)))
    return grade(nome, *n, P, mat, pai)


def _roupa(N, m, q=0):
    """Chapéu, camisa, calça e sapatos estendidos no chão, na posição de quem estaria deitado."""
    g = vazio(0, 0, 0, 0, "roupa_vazia"); m.novo(g); ca = pano("camisa_ch", (0.50, 0.48, 0.43), 0.6, 120, 0.4); cl = pano("calca_ch", (0.060, 0.056, 0.052), 0.6, 100, 0.35); x0, y0 = -1.34, 3.98; W = lambda a, b: (x0 + a * 0.995 - b * 0.10, y0 + a * 0.10 + b * 0.995)
    _panos_chao([W(0.02, -0.235), W(0.62, -0.215), W(0.62, 0.215), W(0.02, 0.235)], ca, g, 1); _panos_chao([W(0.02, 0.20), W(0.17, 0.235), W(0.34, 0.66), W(0.20, 0.70)], ca, g, 2, 0.030, (10, 20)); _panos_chao([W(0.02, -0.20), W(0.17, -0.235), W(0.40, -0.58), W(0.27, -0.66)], ca, g, 3, 0.030, (10, 20)); _panos_chao([W(0.60, -0.195), W(0.84, -0.205), W(0.84, 0.205), W(0.60, 0.195)], cl, g, 4, 0.040)
    _panos_chao([W(0.82, 0.010), W(1.62, 0.090), W(1.62, 0.265), W(0.82, 0.205)], cl, g, 5, 0.036, (30, 10)); _panos_chao([W(0.82, -0.205), W(1.60, -0.235), W(1.60, -0.065), W(0.82, -0.010)], cl, g, 6, 0.036, (30, 10)); pr = liso("couro_ch", (0.022, 0.019, 0.017), 0.32, brilho=0.6)
    for b in (0.175, -0.150): p = W(1.72, b); s = vazio(*p, altura(*p), 96, "sapato_v", g); bola(0.052, 0, -0.055, 0.040, pr, sy=1.75, sz=0.72, pai=s, seg=16); bola(0.045, 0, 0.055, 0.045, pr, sy=1.25, sz=1.0, pai=s, seg=16); torno([(0.030, 0.0), (0.034, 0.012), (0.001, 0.002)], 0, 0.060, 0.082, M("breu"), 14, s)
    es = pano("camisa_somb", (0.17, 0.16, 0.145), 0.6, 120, 0.3); cz = lambda a, b: altura(*W(a, b)) + 0.058
    for lado in (1, -1): _panos_chao([W(-0.035, 0.012 * lado), W(-0.020, 0.105 * lado), W(0.085, 0.120 * lado), W(0.150, 0.014 * lado)], ca, g, 7 + lado, 0.062, (10, 8), "gola_ch"); tubo([(*W(0.152, 0.012 * lado), cz(0.15, 0.0)), (*W(0.088, 0.124 * lado), cz(0.09, 0.12)), (*W(-0.022, 0.110 * lado), cz(-0.02, 0.10) - 0.012)], 0.0055, es, g, "risco_ch", res=2)
    _panos_chao([W(-0.030, -0.080), W(-0.030, 0.080), W(0.060, 0.050), W(0.060, -0.050)], M("breu"), g, 9, 0.050, (8, 6), "gola_dentro"); tubo([(*W(a, 0.020), cz(a, 0.02) - 0.004) for a in (0.15, 0.30, 0.45, 0.60)], 0.0045, es, g, "risco_ch", res=2)
    for a in (0.20, 0.31, 0.42, 0.53): bola(0.0125, *W(a, 0.0), cz(a, 0) + 0.002, M("breu"), sz=0.5, pai=g, seg=8)
    _panos_chao([W(0.600, -0.205), W(0.655, -0.208), W(0.655, 0.208), W(0.600, 0.205)], liso("couro_ch", (0.022, 0.019, 0.017), 0.32, brilho=0.6), g, 10, 0.055, (6, 16), "cinto_ch"); o = vazio(*W(0.628, 0.0), altura(*W(0.628, 0.0)) + 0.066, 5.7, "fivela_v", g); caixa(0.030, 0.026, 0.006, 0, 0, 0, liso("latao_ch", (0.62, 0.60, 0.52), 0.30, 0.9), 0.001, pai=o)
    h = N["esp_chapeu"]; p = W(-0.20, 0.0); c = vazio(*p, altura(*p) + 0.055, 70, "chapeu_ch", g); c.rotation_euler[0] = rad(4); f = pano("palha_ch", (0.56, 0.49, 0.35), 0.9, 150, 0.35); torno([(0.172, 0.0), (0.180, -0.006), (0.160, -0.012), (0.098, -0.004), (0.100, 0.024), (0.096, 0.080), (0.072, 0.108), (0.030, 0.100), (0.001, 0.094)], 0, 0, 0, f, 34, c); torno([(0.1025, 0.0), (0.1020, 0.030), (0.099, 0.032)], 0, 0, 0, liso("fita_palha", (0.030, 0.027, 0.024), 0.6), 34, c); _limpa(N, m, (-1.1, 4.0, 0.7), (-0.2, 4.1, 0.7))


def _poste_torto(N, m, q=0):
    """O poste do quintal, torto, quase deitado por cima do tanque, a lâmpada ainda acesa."""
    a = 24; m.mover(N["poste"], (0, 0, 0), (0, a, 0)); s, c = math.sin(rad(a)), math.cos(rad(a)); dx, dz = 0.76, 2.325; m.mover(N["l_poste"], (dx * c + dz * s - dx, 0, -dx * s + dz * c - dz)); _monte(m, POSTE[0] - 0.05, POSTE[1], 0.34, 0.28, 0.13, 5)


L1 = dict(jar_torneira=_torneira, jar_casinha_porta=_porta_casinha, jar_levanta=_levanta, jar_esp_perto=_esp_perto, jar_esp_cabeca=_esp_gira, jar_mata=_dono, jar_maos_canteiro=_maos, ela_jardim=_ela, jar_galinheiro_aberto=_galinheiro, jar_couves=_couves, jar_carrinho_tombado=_carrinho, jar_vasos_torre=_torre, jar_corrente=_corrente, jar_cabecas=_cabecas, jar_varal_capas=_capas)
L2 = dict(jar_terra_sobe=_terra_sobe, jar_rede=_rede, jar_casinha_afundou=_afundou, jar_urubus=_urubus, jar_cobra=_cobra, jar_lanternas=_lanternas, jar_tanque_moca=_moca, jar_cao_gente=_cao_gente, jar_desce=_desce, jar_poleiro=_poleiro, jar_carrinho_corpo=_corpo_carrinho, jar_gigante=_gigante, jar_cava=_cava, jar_olavo_tabuas=_tabuas, jar_rosa_tanque=_rosa)
L3 = dict(jar_esp_treze=_esp_treze, jar_mesa=_mesa, jar_cadeira_fogo=_fogo, jar_escada=_escada, jar_cadeiras=_cadeiras, jar_escrito=_escrito, jar_cruz_treze=_cruz_treze, jar_mala=_mala, jar_guarda_chuva=_chuva, jar_portao_pregado=_pregado, jar_banco=_banco_vira, jar_roupa_chao=_roupa, jar_poste=_poste_torto)
OITO = [round(k / 7, 3) for k in range(8)]
ANOM = {**L1, **L2, **L3}
NOITES = {k: [2, 3] for k in ANOM}
NOITES.update({k: [3] for k in ("ela_jardim", "jar_esp_treze", "jar_cruz_treze", "jar_varal_capas", "jar_gigante", "jar_mesa")})
QUADROS = dict(jar_torneira=OITO, jar_casinha_porta=OITO, jar_levanta=list(range(8)), jar_esp_perto=[0, 1, 2], jar_esp_cabeca=list(range(8)), jar_mata=[0, 1, 2], jar_maos_canteiro=list(range(6)), ela_jardim=[0, 1], jar_corrente=list(range(6)), jar_terra_sobe=OITO, jar_rede=[-6, -4.4, -2.6, -0.9, 0.9, 2.6, 4.4, 6], jar_cobra=list(range(6)), jar_lanternas=list(range(6)), jar_tanque_moca=OITO, jar_cava=list(range(5)), jar_cadeira_fogo=list(range(6)), jar_mala=[0, 1, 2], jar_guarda_chuva=list(range(4)))
SO_LUZ = {}
PODE = []
