"""CAM 5 · Quarto do Davi: as cinco cenas da história. O que o menino viu e desenhou, a cabana em que ele se escondia, o coelho que aprendeu a vigiar, a casinha com a guarita e quem veio lavar a casa.
Entram no cômodo por base.historia(), na última linha de comodo_davi.py. As pessoas são de gente5b.py."""
from comodo_davi import *
import comodo_davi as C


def _cadeirinha(N, m, q=0):
    """Uma cadeira de balanço como a da avó, do tamanho de uma criança. O coelho, sentado nela, vigia um tapetinho redondo."""
    from comodo_vo import cadeira_balanco
    m.esconder(N["coelho"]); x, y, rz = 2.72, 2.42, -46; b = cadeira_balanco(x, y, rz, False)["base"]; b.scale = (0.62,) * 3; m.novo(b); c = coelho(0, -0.045, 0.348, 0, None, 1.16); c.parent = b; c.scale = (1.16 / 0.62,) * 3; c.location = (0, -0.03, 0.345 / 0.62)
    for o in c.children:                                                               # aqui ele está reto, de cabeça erguida e orelhas em pé
        if o.name.startswith("cabeca"): o.rotation_euler = (rad(-4), rad(3), 0)
    tx, ty = 2.26, 1.99; t = tapete_trancado(tx, ty, 0.30, 0.30, 0, [(0.66, 0.62, 0.52), (0.40, 0.35, 0.27), (0.62, 0.58, 0.48), (0.30, 0.25, 0.19)], 6); m.novo(t); clareia(m, b, CAM, 0.05, 1.0, alvo=(x, y, 0.4)); clareia(m, c, CAM, 0.05, 1.0, alvo=(x, y, 0.5))


def _tres(N, m, q=0):
    """Três cartolinas na parede: a casa e o menino são sempre do mesmo tamanho; a avó, não."""
    m.esconder(N["pipa"]["g"], *N["des"]); al = liso("tacha", (0.55, 0.52, 0.45), 0.3, 0.6, brilho=0.6)
    for k, (x, t) in enumerate(((0.36, 1.2), (1.02, -0.8), (1.68, 1.0))):
        o = papel_plano(f"vo_cresce_{k + 1}.png", x, P - 0.010, 1.62, 0.60, 0.86, 90, 0, alfa=False, ganho=0.82, nome=f"cresce{k}"); o.rotation_euler = Euler((rad(90), rad(t), 0)); m.novo(o); [m.novo(bola(0.009, x + sx * 0.272, P - 0.014, 1.62 + sz * 0.402, al, sy=0.6, seg=12)) for sx in (-1, 1) for sz in (-1, 1)]


TX, TY0, TY1, TZ, TB = 0.76, 1.44, 2.62, 1.56, 0.505                                     # a cabana: cumeeira em x = TX, de TY0 a TY1, na altura TZ; o pano cai até TB, na beira do colchão


def _pregas(sem, n=8):
    """As pregas que caem da corda: onde nasce, quanto entorta, largura (m) e força de cada uma."""
    r = random.Random(sem); return [(0.04 + 0.92 * (k + r.uniform(0.15, 0.85)) / n, r.uniform(-0.06, 0.06), r.uniform(0.012, 0.026), r.uniform(0.45, 1.0)) for k in range(n)]


def _dobra(L_, u, w):
    """0 a 1: quanto o pano está dobrado naquele ponto, pela prega que cai da corda e pelos vincos de lençol guardado passado."""
    s = 0.0
    for a, d, l, f in L_: s += f * (0.62 + 0.38 * math.sin(w * 7.5 + a * 41)) * math.exp(-((u - a - d * w - 0.007 * math.sin(w * 8 + a * 60)) * 1.18 / (l * (0.7 + 1.4 * w))) ** 2)
    v = max([(0.62 + 0.38 * math.sin(w * 11 + a * 30)) * math.exp(-((u - a - 0.002 * math.sin(w * 17)) * 1.18 / 0.008) ** 2) for a in (0.35, 0.70)] + [(0.62 + 0.38 * math.sin(u * 13 + a * 30)) * math.exp(-((w - a - 0.003 * math.sin(u * 11)) * 1.37 / 0.008) ** 2) for a in (0.27, 0.60)]); return min(1.0, s * (1 - 0.35 * w)), v


def _lona(lado, y0=TY0, y1=TY1, sem=1):
    """Um lado da cabana: o lençol estica da cumeeira à beira do colchão, com a barriga e as dobras que o peso faz (e a mossa da mão dela), e sobra um palmo por fora da cama."""
    r = random.Random(sem); fs = [r.uniform(0, 6.28) for _ in range(6)]; PR = _pregas(sem); base_ = 0.52 if lado > 0 else 0.50; cai = 0.20 if lado > 0 else 0.10; L1 = math.hypot(base_, TZ - TB); k = L1 / (L1 + cai)

    def f(u, w):
        y = y0 + (y1 - y0) * u; dob = 0.010 * math.sin(u * 31 + fs[0] + 1.6 * math.sin(w * 3 + fs[1])) + 0.006 * math.sin(u * 57 + fs[2] - w * 2) + 0.008 * math.sin(w * 9 + u * 13 + fs[3]); pr, vi = _dobra(PR, u, w); dob -= 0.016 * pr + 0.003 * vi
        if w < k: t = w / k; b = (0.030 * math.exp(-(((y - 2.135) / 0.085) ** 2 + ((TZ - (TZ - TB) * t - 0.975) / 0.13) ** 2)) if lado > 0 else 0.0) + 0.040 * math.sin(math.pi * t) * (0.7 + 0.3 * math.sin(u * 7 + fs[4])); x = TX + lado * (base_ * t - b + dob * t ** 0.6); z = TZ + 0.012 * math.sin(math.pi * u) * -1 * (1 - t) - (TZ - TB) * t; return (x, y + 0.02 * (u - 0.5) * t, z)
        t = (w - k) / (1 - k); return (TX + lado * (base_ + 0.035 * math.sin(t * 1.6) + dob * (1 + 0.8 * t)), y + 0.02 * (u - 0.5), TB - cai * t * (1 - 0.18 * math.sin(u * 5 + fs[5])))
    return f


def _oitao(u0, s, a, b, sem):
    """A boca da cabana, fechada com a sobra do lençol em pregas: a beira acompanha os dois lados (a e b) na ponta u0."""
    r = random.Random(sem); q = r.uniform(0, 6.28); ka, kb = (math.hypot(w_, TZ - TB) for w_ in (0.52, 0.50)); ka, kb = ka / (ka + 0.20), kb / (kb + 0.10)

    def f(u, w): t = max(0.004, w); p1, p0 = a(u0, t * ka), b(u0, t * kb); e = math.sin(math.pi * u) ** 0.5; return (p0[0] + (p1[0] - p0[0]) * u, (p0[1] + (p1[1] - p0[1]) * u) + s * e * (-0.004 + 0.030 * t * math.sin(u * 26 + q) * (0.4 + 0.6 * t) + 0.024 * math.sin(math.pi * w)), p0[2] + (p1[2] - p0[2]) * u)
    return f


def _lencol():
    """Lençol fino contra a luz. Onde ele está dobrado (atributo "dobra") passa menos claridade, e a prega aparece como um risco escuro."""
    novo = "lencol_t" not in base._mats; mt = pano_fino("lencol_t", (0.42, 0.40, 0.35), 0.70, 0.85)
    if novo:
        nt = mt.node_tree; at = nt.nodes.new("ShaderNodeAttribute"); at.attribute_name = "dobra"
        for n in list(nt.nodes):
            if n.type not in ("BSDF_PRINCIPLED", "BSDF_TRANSLUCENT"): continue
            e = n.inputs["Base Color" if n.type == "BSDF_PRINCIPLED" else "Color"]; c = tuple(e.default_value); mx = nt.nodes.new("ShaderNodeMixRGB"); mx.inputs[1].default_value = c; mx.inputs[2].default_value = (*[k * 0.34 for k in c[:3]], 1); nt.links.new(at.outputs["Fac"], mx.inputs[0]); nt.links.new(mx.outputs[0], e)
    return mt


def _cabana(N, m, q=0):
    """A cabana de lençol em cima da cama, acesa por dentro: no pano, a sombra de um menino com as mãos nos olhos. Do lado de fora, ela, agachada, com uma mão no lençol."""
    m.esconder(N["coelho"], N["banquinho"]); pf = _lencol(); fa, fb = _lona(1, sem=3), _lona(-1, sem=5); NU, NW = 200, 160; lona = grade("cabana_l", NU, NW, fa, pf, None, 0.0); PR = _pregas(3); lona.data.attributes.new("dobra", "FLOAT", "POINT").data.foreach_set("value", [min(1.0, 0.90 * p_ + 0.34 * v_) for j in range(NW + 1) for i in range(NU + 1) for p_, v_ in (_dobra(PR, i / NU, j / NW),)]); outro = grade("cabana_o", 70, 50, fb, pf, None, 0.0); bocas = [grade("cabana_b", 48, 30, _oitao(u0, s_, fa, fb, 4 + s_), pf, None, 0.0) for u0, s_ in ((0.004, -1), (0.996, 1))]; m.novo(lona, outro, *bocas)
    co = pano("corda_c", (0.50, 0.44, 0.33), 0.9, 200, 0.2); md = madeira("cabo_v", (0.42, 0.30, 0.18), (0.27, 0.18, 0.11), 2, 0.5); m.novo(tubo([(TX, 1.375, TZ + 0.02), (TX, 1.9, TZ - 0.004), (TX, 2.6, TZ + 0.004), (TX, P - 0.01, TZ + 0.12)], 0.0075, co, res=3), cil(0.013, 1.62, TX, 1.365, 0.0 + 0.81, md, "Z", 14), tubo([(TX - 0.02, 1.350, 0.80), (TX + 0.02, 1.350, 0.815), (TX + 0.018, 1.392, 0.83), (TX - 0.02, 1.392, 0.845), (TX - 0.02, 1.350, 0.86), (TX + 0.02, 1.350, 0.875)], 0.006, co, res=3)); m.novo(bola(0.014, TX, P - 0.012, TZ + 0.12, M("ferro"), seg=10))
    d = figura("davi_tenda", 0.575, 1.88, CZ + 0.050, 90); m.novo(d); so = bpy.data.collections.new("so_menino"); [so.objects.link(o) for o in filhos(d) if o.type in CORPO]; tela = bpy.data.collections.new("so_tela"); tela.objects.link(lona); cama = bpy.data.collections.new("so_cama"); [cama.objects.link(o) for o in N["cama_px"] if o.type == "MESH"]
    s = foco(-1.55, 1.93, 1.20, 132, (1.05, 1.90, 0.92), 60, "lamp"); s.data.shadow_soft_size = 0.045; s.light_linking.receiver_collection = tela; s.light_linking.blocker_collection = so; m.novo(s)      # o contorno do menino: esta luz só vê a tela e só ele a tapa
    for y in (1.72, 2.36): l = ponto(TX - 0.08, y, 1.02, 0.50, "lamp", 0.10, (1.0, 0.86, 0.66)); l.light_linking.blocker_collection = cama; m.novo(l)
    m.mover(N["lousa"]["g"], (0.15, 0.03, 0)); x, y = 1.64, 2.42; e = figura("ela_tenda", x, y, 0, -62); m.novo(e); col = bpy.data.collections.new("so_ela"); [col.objects.link(o) for o in filhos(e) if o.type in CORPO]; a = area(1.02, 2.02, 0.95, 5.0, (1, 0.25, 0.05), 0.55, "lamp", (1.0, 0.88, 0.70)); a.light_linking.receiver_collection = col; m.novo(a); clareia(m, e, CAM, 0.070, 1.0, alvo=(x, y, 0.8))


def _miudo(cor, nome): return liso("mini_" + nome, cor, 0.6, brilho=0.3)


def _boneco_vigia(x, y, z, rz, pai, esc=1.0):
    """Boneco de pano de uniforme, sentado: 15 cm."""
    g = vazio(x, y, z, rz, "boneco", pai); g.scale = (esc,) * 3; pr = pano("mini_jaq", (0.130, 0.135, 0.150), 0.4, 200, 0.2); pe = pano("mini_pele", (0.56, 0.46, 0.38), 0.4, 200, 0.2)
    torno([(0.004, 0), (0.030, 0.004), (0.029, 0.040), (0.024, 0.066), (0.010, 0.074)], 0, 0, 0, pr, 18, g); bola(0.0215, 0, -0.002, 0.092, pe, pai=g, seg=16); torno([(0.0235, 0), (0.0235, 0.010), (0.016, 0.018), (0.001, 0.020)], 0, 0, 0.097, M("breu"), 18, g); caixa(0.030, 0.020, 0.003, 0, -0.028, 0.097, M("breu"), 0.001, pai=g)
    for s in (-1, 1): tubo([(s * 0.016, 0, 0.010), (s * 0.018, -0.040, 0.012), (s * 0.018, -0.046, -0.030)], 0.0095, pr, g, res=4); tubo([(s * 0.028, 0, 0.060), (s * 0.038, -0.020, 0.040), (s * 0.026, -0.044, 0.044)], 0.0075, pr, g, res=4); bola(0.0085, s * 0.026, -0.048, 0.045, pe, pai=g, seg=10)
    return g


def _boneca_dela(x, y, z, rz, pai, alt=0.36, tomba=15):
    """Boneca de pano preta e comprida, sem rosto, os braços até os joelhos, inclinada para a frente."""
    g = vazio(x, y, z, rz, "boneca", pai); g.rotation_euler[0] = rad(tomba); pr = pano("mini_preto", (0.012, 0.011, 0.012), 0.4, 160, 0.2); br = pano("mini_branco", (0.62, 0.59, 0.52), 0.4, 200, 0.2); h = alt
    torno([(0.036, 0), (0.030, h * 0.12), (0.020, h * 0.45), (0.023, h * 0.70), (0.013, h * 0.80), (0.007, h * 0.84)], 0, 0, 0, pr, 20, g); bola(0.0200, 0, -0.006, h * 0.90, br, sz=1.25, pai=g, seg=18); [tubo([(s * 0.020, 0, h * 0.75), (s * 0.034, -0.012, h * 0.52), (s * 0.030, -0.034, h * 0.30)], 0.0060, pr, g, res=4) for s in (-1, 1)]; [bola(0.0080, s * 0.030, -0.037, h * 0.285, br, sz=1.6, pai=g, seg=10) for s in (-1, 1)]
    ca = liso("mini_cabelo", (0.030, 0.028, 0.028), 0.7); rnd = random.Random(4)
    for k in range(15): a = math.pi * (0.02 + 0.96 * k / 14); cx, cy = math.cos(a) * 0.0185, math.sin(a) * 0.0185; tubo([(cx * 0.3, cy * 0.4 - 0.002, h * 0.90 + 0.026), (cx * 1.1, cy - 0.004, h * 0.90 + 0.008), (cx * 1.25, cy, h * 0.90 - 0.040), (cx * 1.2 + rnd.uniform(-0.004, 0.004), cy, h * 0.90 - 0.085)], 0.0030, ca, g, res=3)
    return g


def _casinha(N, m, q=0):
    """A casa em miniatura, aberta por cima, uma luz em cada cômodo. Do lado, a guarita: um boneco olha a telinha acesa, e a boneca preta se inclina por cima dele."""
    LX, LY, A_, e = 1.04, 0.68, 0.30, 0.014; g = vazio(2.46, 2.20, 0, 29, "casinha"); m.novo(g); pa = liso("mini_parede", (0.60, 0.57, 0.50), 0.85, brilho=0.1); ch = madeira("mini_chao", (0.24, 0.150, 0.090), (0.150, 0.092, 0.056), 0, 0.55); ba = madeira("mini_base", (0.13, 0.075, 0.042), (0.07, 0.04, 0.024), 0, 0.45); caixa(LX + 0.05, LY + 0.05, 0.022, 0, 0, 0, ba, 0.004, pai=g); caixa(LX, LY, 0.004, 0, 0, 0.022, ch, 0, pai=g); z0 = 0.026

    def par(x0, y0, x1, y1, vaos=(), alt=A_):
        """Parede reta com vãos de porta (posição ao longo dela, largura)."""
        c = math.hypot(x1 - x0, y1 - y0); u = ((x1 - x0) / c, (y1 - y0) / c); rz = math.degrees(math.atan2(u[1], u[0])); t = 0.0
        for v, w in [*sorted(vaos), (c + 9, 0)]:
            fim = min(c, v - w / 2)
            if fim > t: s = (t + fim) / 2; caixa(fim - t + (e if t == 0 else 0), e, alt, x0 + u[0] * s, y0 + u[1] * s, z0, pa, 0.002, rz=rz, pai=g)
            if v < c: caixa(w + 0.002, e, alt - 0.200, x0 + u[0] * v, y0 + u[1] * v, z0 + 0.200, pa, 0.001, rz=rz, pai=g)
            t = v + w / 2
    X0, X1, Y0, Y1 = -LX / 2, LX / 2, -LY / 2, LY / 2; xs, yc0, yc1 = -0.14, -0.055, 0.075                                     # à esquerda sala e cozinha; à direita o corredor, com a Vó de um lado e o Davi do outro
    par(X0, Y1, X1, Y1); par(X0, Y0, X0, Y1, [(0.18, 0.09)]); par(X1, Y0, X1, Y1); par(X0, Y0, X1, Y0, (), 0.075); par(xs, Y0, xs, Y1, [(LY / 2 + 0.01, 0.09)]); par(X0, -0.02, xs, -0.02, [(0.27, 0.09)]); par(xs, yc1, X1, yc1, [(0.20, 0.08)]); par(xs, yc0, X1, yc0, [(0.38, 0.08)], 0.16)
    es, cl, me, fe = _miudo((0.10, 0.058, 0.034), "escuro"), _miudo((0.62, 0.59, 0.52), "claro"), _miudo((0.32, 0.20, 0.12), "medio"), _miudo((0.20, 0.20, 0.21), "ferro"); B = lambda w, d, h, x, y, z, mt, r=0.003: caixa(w, d, h, x, y, z0 + z, mt, r, pai=g)
    B(0.19, 0.07, 0.045, -0.33, 0.285, 0, me, 0.010); B(0.19, 0.022, 0.095, -0.33, 0.315, 0, me, 0.008); B(0.075, 0.050, 0.050, -0.20, 0.10, 0, es); B(0.060, 0.040, 0.052, -0.20, 0.10, 0.050, fe); B(0.20, 0.13, 0.003, -0.335, 0.165, 0, cl, 0)          # sala: sofá, televisão, tapete
    B(0.15, 0.10, 0.006, -0.35, -0.185, 0.070, cl); [B(0.010, 0.010, 0.070, -0.35 + sx * 0.062, -0.185 + sy * 0.038, 0, me, 0) for sx in (-1, 1) for sy in (-1, 1)]; [B(0.040, 0.040, 0.040, -0.35 + dx, -0.185 + dy, 0, es) for dx, dy in ((0, 0.085), (0, -0.085), (0.115, 0), (-0.115, 0))]; B(0.075, 0.055, 0.150, -0.195, -0.070, 0, cl, 0.006)      # cozinha: mesa, bancos, geladeira
    B(0.62, 0.050, 0.003, 0.20, 0.010, 0, cl, 0)                                                                                       # corredor: a passadeira
    B(0.13, 0.20, 0.050, 0.425, 0.220, 0, es); B(0.120, 0.150, 0.016, 0.425, 0.200, 0.050, cl, 0.006); B(0.13, 0.012, 0.115, 0.425, 0.326, 0, es); [B(w, d, h, 0.10 + x, 0.20 + y, z, es, 0.002) for w, d, h, x, y, z in ((0.070, 0.065, 0.008, 0, 0, 0.045), (0.070, 0.008, 0.095, 0, 0.034, 0.045), (0.008, 0.100, 0.008, -0.033, 0, 0.0), (0.008, 0.100, 0.008, 0.033, 0, 0.0), (0.008, 0.008, 0.045, -0.030, -0.028, 0.0), (0.008, 0.008, 0.045, 0.030, -0.028, 0.0), (0.008, 0.008, 0.045, -0.030, 0.028, 0.0), (0.008, 0.008, 0.045, 0.030, 0.028, 0.0))]      # Vó: cama e cadeira de balanço
    B(0.175, 0.095, 0.045, 0.415, -0.265, 0, fe); B(0.140, 0.090, 0.012, 0.400, -0.265, 0.045, cl, 0.005); B(0.125, 0.055, 0.170, 0.03, -0.100, 0, es); bola(0.016, 0.21, -0.255, z0 + 0.016, cl, pai=g, seg=14)                       # Davi: cama, guarda-roupa, bola
    lz = luz_mat("mini_luz", 5.0, (1.0, 0.88, 0.68))
    for x, y, en in ((-0.33, 0.150, 0.10), (-0.33, -0.170, 0.10), (0.20, 0.010, 0.05), (0.24, 0.200, 0.10), (0.22, -0.190, 0.10)): bola(0.011, x, y, z0 + 0.235, lz, pai=g, seg=12); w = g.matrix_basis @ Vector((x, y, z0 + 0.235)); m.novo(ponto(w.x, w.y, w.z, en, "lamp", 0.018, (1.0, 0.88, 0.68)))
    h = vazio(3.12, 2.55, 0, 29, "guarita_m"); m.novo(h); G_ = 0.34; caixa(G_ + 0.04, G_ + 0.04, 0.020, 0, 0, 0, ba, 0.004, pai=h); caixa(G_ - 0.01, G_ - 0.01, 0.003, 0, 0, 0.020, liso("mini_piso_g", (0.46, 0.43, 0.37), 0.85, brilho=0.1), 0, pai=h); [caixa(w, d, 0.215, x, y, 0.020, pa, 0.002, pai=h) for w, d, x, y in ((G_, e, 0, G_ / 2), (e, G_, -G_ / 2, 0), (e, G_, G_ / 2, 0))]; caixa(G_, e, 0.050, 0, -G_ / 2, 0.020, pa, 0.002, pai=h)
    caixa(0.24, 0.085, 0.008, 0, 0.115, 0.098, me, 0.002, pai=h); [caixa(0.010, 0.075, 0.078, s * 0.11, 0.115, 0.020, me, 0, pai=h) for s in (-1, 1)]; caixa(0.120, 0.045, 0.092, 0, 0.128, 0.106, _miudo((0.05, 0.05, 0.052), "tv"), 0.005, pai=h)
    tl = foto_mat("tx_tela_guarita", os.path.join(TEX, "tela_guarita.png"), None, "UV", "FLAT", 1.0, 0.4); b = next(n for n in tl.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); im = b.inputs["Base Color"].links[0].from_socket; tl.node_tree.links.new(im, b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = 4.0; plano(0.100, 0.072, 0, 0.1045, 0.152, tl, 90, 0, h, "telinha")
    caixa(0.050, 0.050, 0.044, 0, 0.012, 0.020, es, 0.003, pai=h); _boneco_vigia(0, 0.010, 0.066, 180, h, 1.25); _boneca_dela(0.0, -0.105, 0.020, 180, h, 0.42, 17); w = h.matrix_basis @ Vector((0, 0.07, 0.19)); m.novo(ponto(w.x, w.y, w.z, 0.09, "lamp", 0.02, (0.85, 0.92, 1.0))); w = h.matrix_basis @ Vector((0.05, -0.02, 0.42)); m.novo(ponto(w.x, w.y, w.z, 0.42, "lamp", 0.02, (1.0, 0.88, 0.68)))


def _lavador(N, m, q=0):
    """Um Lavador sentado no chão, de pernas cruzadas, como criança, com o trenzinho parado na frente dele. Só tirou da pista."""
    x, y, rz = 2.54, 2.30, 22; g = m.novo(figura("lavador_chao", x, y, 0, rz)); bpy.context.view_layer.update(); W = g.matrix_world; inv = N["trem"]["g"].matrix_world.inverted(); K = 1.5
    for c, dx, dy, t in zip(N["trem"]["vagoes"], (-0.255, -0.050, 0.155), (-0.560, -0.590, -0.565), (9, -1, -10)):      # no colo eles sumiam na sombra da capa
        p = inv @ (W @ Vector((dx, dy, 0))); m.mover(c, (p.x, p.y, 0.001 - 0.0125 * K), giro=(0, 0, rz + t + 8 - math.degrees(c.rotation_euler[2])), abs_=True); m.escala(c, (K,) * 3)
    clareia(m, g, CAM, 0.045, 1.0, alvo=(x, y, 0.6)); [clareia(m, c, CAM, 0.10, 1.0, alvo=(x + 0.2, y - 0.5, 0.05)) for c in N["trem"]["vagoes"]]


PODE = [("cadeira_base", "coelho"), ("cadeira_base", "tapete_oval"), ("cabana_l", "coberta"), ("cabana_o", "coberta"), ("cabana_b", "coberta"), ("cabana_l", "caixa"), ("cabana_b", "cabana_l"), ("cabana_b", "cabana_o"), ("cabana_l", "cabana_o"), ("ela_tenda", "cabana_l"), ("davi_tenda", "coberta"), ("lavador_chao", "trem"), ("vagao", "lavador_chao"), ("papel", "caixa")]
ANOM = {"davi_cadeirinha": _cadeirinha, "davi_tres_desenhos": _tres, "davi_cabana": _cabana, "davi_casinha": _casinha, "davi_lavador": _lavador}
NOITES = {"davi_cadeirinha": [2, 3], "davi_tres_desenhos": [2, 3], "davi_cabana": [2, 3], "davi_casinha": [3], "davi_lavador": [3]}
QUADROS = {}
