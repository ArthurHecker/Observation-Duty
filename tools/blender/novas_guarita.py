"""CAM 0, rodada 7: quem toca o interfone, e o que chega perto de você pelas costas."""
from comodo_guarita import *
import comodo_guarita as C
from comum import clareia
from gente5a import _eixo
from gente5b import estampa
from mobilia import marca, olha_camera, telefone, voa

_sm = lambda t: (lambda q: q * q * (3 - 2 * q))(max(0.0, min(1.0, t)))
_k = lambda q, n=8: max(0, min(n - 1, int(round(q * (n - 1)))))                          # o quadro da figura para q de 0 a 1


def _poe(m, nome, o, rz, v=0, alvo=None, forca=0.35):
    """Põe a figura na cena e, com alvo, clareia só ela."""
    g = figura(nome, *o, rz, v); m.novo(g)
    if alvo: clareia(m, g, CAM, forca, 1.0, alvo=alvo)
    return g


# ── quem toca o interfone ──────────────────────────────────────────
def _visita(nome, forca=0.5, v=0, onde=PORTA, rz=None):
    """Alguém parado na frente da porta, com o rosto erguido para a câmera. Quem não é gente pode estar de costas, com a cabeça virada."""
    def f(N, m, q=0): x, y = onde; _poe(m, nome, (x, y, GZ), olha_camera(CAM, x, y) if rz is None else rz, v, (x, y, 1.50), forca)
    return f


# ── coisas fazendo o que não deviam ────────────────────────────────
def _sino(N, m, q=0): m.mover(N["sino_b"], giro=(0, q, 0))


def _telefone(N, m, q=0):
    """O telefone da mesa está do lado de fora, no parapeito, e o fone balança pendurado pelo fio."""
    m.esconder(N["tel"]); t = telefone(-5.500, 9.165, 0.742, 90, 0.92); esconde(t["fio"]); m.novo(t["g"]); b = t["fone"]; p = vazio(-5.383, 9.075, 0.738, 0, "fone_solto"); mt = liso("baquelite", (0.018, 0.017, 0.017), 0.16, brilho=0.8)
    b.parent = p; b.location = (0.0, 0.0, -0.285); b.rotation_euler = (0, rad(90), 0); b.scale = (0.95,) * 3
    tubo([(0.0065 * math.cos(k * 1.25), 0.0065 * math.sin(k * 1.25), -0.003 - 0.0018 * k) for k in range(104)], 0.0024, mt, p, res=3); p.rotation_euler[0] = rad(q); m.novo(p); m.novo(tubo([(-5.462, 9.075, 0.752), (-5.420, 9.074, 0.748), (-5.394, 9.075, 0.747), (-5.383, 9.075, 0.736)], 0.0038, mt, res=6))


def _leite(N, m, q=0):
    """A garrafa tomba no parapeito e o leite desce pela parede."""
    s = _sm(q / 0.16); m.mover(N["leite"], (0, -0.012 * s, 0.038 * s), (-90 * s, 0, 0)); L = max(0.0, (q - 0.13) / 0.87)
    if L <= 0: return
    br = liso("leite_e", (0.80, 0.80, 0.78), 0.22, brilho=0.7); g = vazio(nome="leite_caido"); a = _sm(L * 2.2); bola(1.0, -5.452, 9.262, 0.7415, br, 0.030, 0.012 + 0.052 * a, 0.0042, g, "poca_leite", 22)
    for k, (y, r, dem, comp) in enumerate(((9.262, 0.0125, 0.0, 0.62), (9.236, 0.0085, 0.14, 0.40), (9.292, 0.0095, 0.08, 0.50), (9.210, 0.0065, 0.30, 0.24), (9.318, 0.0060, 0.36, 0.17))):
        t = max(0.0, L - dem) / (1 - dem)
        if t <= 0: continue
        z1 = 0.735 - comp * t ** 0.8; P = [(-5.445, y, 0.7425), (-5.404, y, 0.7415), (-5.4005, y, 0.715)]
        if z1 < 0.672: P += [(-5.4005, y, 0.680), (-5.424, y + 0.002, 0.655)] + [(-5.4275, y + 0.0045 * math.sin(j * 0.9 + k), 0.655 + (z1 - 0.655) * j / 9) for j in range(1, 10)]
        o = tubo(P, r, br, g, res=6); bola(1.0, P[-1][0] + 0.001, P[-1][1], P[-1][2], br, r * 0.8, r * 1.35, r * 2.0, g, "gota", 14)
    m.novo(g)


def _placa(N, m, q=0): m.novo(papel_plano("r7_guarita_14.png", 0, -0.0135, 0.106, 0.300, 0.208, 90, 0, N["placa13"], False, 0.28))


def _vassoura(N, m, q=0):
    """A vassoura enfiada atrás da maçaneta, pelo lado de fora: quem está dentro não sai."""
    m.esconder(N["vassoura_g"]); e = _eixo(None, (-5.4735, 7.560, 0.20), (0, 0.262, 1.0), (0, 1, -0.262), "vassoura_porta"); vassoura(e); e.scale = (1, 0.72, 1); m.novo(e)


def _retratos(N, m, q=0):
    """Dez fotos suas, de costas, pregadas na porta: cada uma tirada de mais perto."""
    rnd = random.Random(3); P = [(7.452, 1.185), (7.606, 1.170), (7.445, 0.985), (7.598, 0.968), (7.752, 0.945), (7.462, 0.782), (7.618, 0.768), (7.775, 0.748), (7.510, 0.582), (7.690, 0.566)]
    for k, (y, z) in enumerate(P): o = papel_plano("r7_guarita_foto_%d.png" % k, -5.4995 + 0.0011 * k, y, z, 0.147, 0.179, 90, 90, None, False, 0.35); o.rotation_euler[1] = rad(rnd.uniform(-8, 8)); o.name = "papel_foto"; m.novo(o)


def _vira(N, m, q=0): o = marca(m, "r7_guarita_vira_%d.png" % _k(q), -5.4992, 7.648, 0.700, 0.545, 0.640, 90, 90, 0.9)


def _muro(N, m, q=0):
    """A porta foi murada. Num tijolo que falta aparecem quatro dedos."""
    m.esconder(N["porta_gua"]); rnd = random.Random(11); g = vazio(nome="muro_porta"); cor = [textura(f"tijolo_{k}", "stone_wall_04", 0.6, c, rel=0.8, sujeira=0.5) for k, c in enumerate(((0.40, 0.20, 0.13), (0.33, 0.155, 0.10), (0.47, 0.26, 0.175)))]; ar = textura("massa_muro", "plastered_wall_04", 0.7, (0.66, 0.65, 0.61), rel=1.0, sujeira=0.3); L_, A_, J = 0.185, 0.0600, 0.0125; y0, y1 = 7.366, 7.934; falta = (22, 1)
    for r in range(28):
        z = 0.125 + r * (A_ + J); y = y0 - (0.5 * (L_ + J) if r % 2 else 0); k = 0
        while y < y1:
            a, b = max(y0, y), min(y1, y + L_)
            if b - a > 0.03 and (r, k) != falta: caixa(0.085, b - a, A_, -5.500 + rnd.uniform(-0.004, 0.004), (a + b) / 2, z, rnd.choice(cor), 0.005, rnd.uniform(-1.0, 1.0), pai=g)
            if (r, k) == falta: vao = (a, b, z)
            y += L_ + J; k += 1
    a, b, z = vao; [caixa(0.060, d - c, h, -5.502, (c + d) / 2, zz, ar, 0, pai=g) for c, d, zz, h in ((y0, y1, 0.12, z - J - 0.12 + 0.004), (y0, y1, z + A_ + J - 0.004, 2.10 - z - A_ - J + 0.004), (y0, a - 0.004, z - J, A_ + 2 * J), (b + 0.004, y1, z - J, A_ + 2 * J))]; caixa(0.004, b - a + 0.03, A_ + 0.03, -5.565, (a + b) / 2, z - 0.015, M("breu"), 0, pai=g); m.novo(g)
    f = figura("dedos_fresta", -5.4575, (a + b) / 2, z - J + 0.012, 90, 0); m.novo(f); clareia(m, f, CAM, 0.25, 1.0, alvo=(-5.45, (a + b) / 2, z))


# ── a porta ────────────────────────────────────────────────────────
def _macaneta(N, m, q=0): m.mover(N["macaneta_f"], giro=(44 * _sm(q), 0, 0)); _poe(m, "macaneta_mao", (-5.02, 7.18, 0.12), 270, _k(q), (-5.35, 7.65, 0.95), 0.35)


def _porta_dedos(N, m, q=0):
    """A porta abre um palmo. Primeiro os dedos na beira; depois o rosto de quem estava lá dentro."""
    m.mover(N["porta_gua"], giro=(0, 0, -52 * _sm(q)))
    if q < 0.65: f = figura("dedos_fresta", 0, 0, 0, 0, 0, N["porta_gua"]); M_ = Matrix(((0, -1, 0), (0, 0, 1), (-1, 0, 0))).to_4x4(); M_.translation = Vector((0.0195, 0.581, 1.045)); f.matrix_local = M_; m.novo(f); clareia(m, f, CAM, 0.25, 1.0, alvo=(-5.3, 7.85, 1.17))    # com a porta mais aberta o braço apareceria solto
    if q > 0.12: _poe(m, "atras_porta", (-5.905, 7.700 + 0.090 * _sm((q - 0.1) / 0.7), GZ), 90, 0, (-5.8, 7.78, 1.70), 0.40)


def _sentado(N, m, q=0): g = _poe(m, "sentado12", (-5.498, 7.65, GZ), 90, _k(q), (-5.2, 7.65, 0.85), 0.40); estampa(m, g, "numero_12.png", 0.24, 0.186, 0.0, -0.045, ganho=1.6)


def _cabelo(N, m, q=0): _poe(m, "cabelo_postigo", (-5.98, 7.65, 0.12), 90, _k(q), (-5.35, 7.65, 1.05), 0.45)


def _duplo(N, m, q=0):
    """A lâmpada da porta apaga. Quando volta, você está lá fora, parado embaixo dela, e continua sentado lá dentro."""
    k = _k(q); f = (1.0, 0.35, 0.0, 0.0, 0.0, 0.22, 1.0, 1.0)[k]; m.luz(N["l_porta"], 40.0 * f)
    if f < 1: m.material(N["bulbo_porta"], luz_mat("bulbo_fraco", 13, (1.0, 0.70, 0.40)) if f else liso("bulbo_apagado", (0.42, 0.40, 0.36), 0.2, brilho=0.6))
    if k >= 4: x, y = PORTA; _poe(m, "voce_porta", (x, y, GZ), olha_camera(CAM, x, y), 1 if k == 7 else 0, (x, y, 1.50) if f else None, 0.30)


# ── a janela e o telhado ───────────────────────────────────────────
def _tres(N, m, q=0): g = _poe(m, "tres_vidro", (-5.10, 8.70, GZ), 270, _k(q, 7), (-5.3, 8.70, 1.45), 0.30); estampa(m, g, "veu_costas.png", 0.32, 0.136, 0.0, -0.01, marca="costas_n")


def _debaixo_chuva(N, m, q=0): m.esconder(N["chuva"]); _poe(m, "sob_chuva", (-4.865, 9.13, GZ + 0.018), 268, 0, (-4.9, 9.13, 1.5), 0.22)


def _telhado(N, m, q=0): k = _k(q); s = _sm(q / 0.78); _poe(m, "bracos_telhado", (-5.06, 8.37, 1.30 * (1 - s)), 90, (0, 0, 0, 0, 0, 0, 1, 2)[k], (-5.35, 8.31, 1.72), 0.50)


def _crianca(N, m, q=0): _poe(m, "menina_aponta", (-6.28, 8.96, GZ + 0.02), 0, _k(q, 6), (-6.2, 8.90, 1.15), 0.42)


def _silencio(N, m, q=0):
    """Alguém passa agachado por baixo da janela, da direita para a esquerda, para embaixo de você e pede silêncio para a câmera."""
    k = _k(q); y = (9.18, 9.04, 8.90, 8.76, 8.66, 8.62, 8.62, 8.62)[k]; _poe(m, "escondido", (-5.10, y, GZ), 0, (0, 1, 0, 1, 2, 3, 4, 5)[k], (-5.0, y - 0.25, 0.90), 0.45)


def _velha(N, m, q=0):
    """Uma velha sentada na calçada, numa cadeira de plástico, vendo você pela janela. A cabeça dela cai para trás."""
    m.novo(modelo("plastic_monobloc_chair_01", -4.74, 9.00, GZ, 270, alt=0.88, tom=0.80)); _poe(m, "velha_calcada", (-4.74, 9.00, GZ), 270, _k(q), (-4.85, 9.00, 1.20), 0.32)


def _lanterna(N, m, q=0):
    """Um círculo de luz de lanterna anda pela porta e pela parede, procurando, e para na sua nuca. Na rua não há ninguém segurando a lanterna."""
    P = ((-5.43, 7.53, 0.78), (-5.43, 7.66, 1.46), (-5.43, 7.84, 1.05), (-5.43, 8.03, 1.42), (-5.60, 8.24, 0.98), (-6.30, 8.40, 1.04), (-6.42, 8.36, 1.33)); t = max(0.0, min(1.0, q / 0.88)) * (len(P) - 1); i = min(len(P) - 2, int(t)); k = _sm(t - i)
    m.novo(foco(0.30, 9.30, 1.60, 1900.0, [a + (b - a) * k for a, b in zip(P[i], P[i + 1])], 5.2, "out", 0.012, (1.0, 0.96, 0.88), 0.20, "lanterna"))


def _tira(pai, A, B, cai=0.05, torce=0.0, larg=0.084, passo=0.092):
    """Fita zebrada de A a B, em pé, com a barriga do peso e uma volta leve. As faixas são de malha: claras e escuras, inclinadas."""
    A, B = Vector(A), Vector(B); d = B - A; L = d.length; n = Vector((d.y, -d.x, 0)); n = (n if n.x > 0 else -n).normalized(); n = n if abs(n.x) + abs(n.y) > 0 else Vector((1, 0, 0)); eixo = d.normalized(); cima = eixo.cross(n); cima = cima if cima.z > 0 else -cima; F = ([], []); V = ([], [])

    def p_(c, v): c = max(0.0, min(L, c)); s = c / L; a = torce * math.sin(s * math.pi * 2.0 + 0.6); w = cima * math.cos(a) + n * math.sin(a); return tuple(A + d * s + Vector((0, 0, -cai * 4 * s * (1 - s))) + n * (0.004 * math.sin(s * 31)) + w * ((v - 0.5) * larg))
    for k in range(-1, int(L / passo) + 2):
        q = k % 2; b = len(V[q]); nu, nv = 5, 3
        for j in range(nv):
            for i in range(nu): v = j / (nv - 1); V[q].append(p_((k + i / (nu - 1)) * passo + v * 0.075 - 0.0375, v))
        F[q].extend((b + j * nu + i, b + j * nu + i + 1, b + (j + 1) * nu + i + 1, b + (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1))
    for q, mt in enumerate((liso("fita_escura", (0.022, 0.022, 0.022), 0.35, brilho=0.4), liso("fita_clara", (0.74, 0.72, 0.64), 0.35, brilho=0.4))): malha("fita_policia", V[q], F[q], mt, True, pai)


def _fita(N, m, q=0):
    """A guarita isolada como cena de crime: duas voltas de fita do pilar até a van e um X na porta. E você lá dentro, trabalhando."""
    g = vazio(nome="fita_policia"); _tira(g, (-5.160, 7.190, 1.15), (-5.090, 9.800, 1.37), 0.055, 0.30); _tira(g, (-5.160, 7.190, 0.93), (-5.090, 9.800, 1.00), 0.070, -0.35); [_tira(g, (-5.160, 7.186, z), (-5.160, 7.026, z), 0.0) for z in (1.15, 0.93)]      # a ponta some atrás da quina da van; no pilar, para antes da grade
    _tira(g, (-5.402, 7.325, 2.00), (-5.402, 7.975, 0.80), 0.012, 0.12); _tira(g, (-5.390, 7.325, 0.80), (-5.390, 7.975, 2.00), 0.012, -0.12); m.novo(g)


# ── dentro, a rua e a van ──────────────────────────────────────────
def _abraco(N, m, q=0): _poe(m, "abraco", (-7.02, 8.36, 0.0), 90, _k(q), (-6.2, 8.36, 0.98), 0.40)


def _mesa(N, m, q=0): m.esconder(N["tel"]); _poe(m, "mesa_terno", (-7.36, 8.97, 0.86), 90, _k(q), (-7.2, 9.0, 1.45), 0.40)


def _virado(N, m, q=0): m.esconder(N["vigia"]); m.mover(N["cadeira"], giro=(0, 0, 180)); _poe(m, "vigia_vira", CAD[:3], 90, _k(q), (-6.4, 8.36, 1.25), 0.45)


def _estatua(N, m, q=0):
    """A cada visita, a estátua está mais perto: na rua, na janela, atrás de você."""
    k = int(q)
    if k == 0: _poe(m, "estatua", (-11.20, 11.22, 0.0), olha_camera(CAM, -11.20, 11.22), 0, (-11.20, 11.22, 1.6), 0.45)
    elif k == 1: m.esconder(N["vassoura_g"]); _poe(m, "estatua", (-5.02, 9.46, GZ), olha_camera(CAM, -5.02, 9.46), 1, (-5.0, 9.46, 1.5), 0.35)
    else: _poe(m, "estatua", (-6.40, 9.125, GZ + 0.02), -6, 2, (-6.4, 9.0, 1.4), 0.40)


def _van(N, m, q=0): _poe(m, "sobe_van", (-5.33, 10.02, 0.0), 90, _k(q), (-5.1, 10.0, 2.1), 0.40)


ANOM = {
    "gua_visita_nelson": _visita("vis_nelson", 0.80), "gua_visita_padeiro": _visita("vis_padeiro", 0.55), "gua_visita_onze": _visita("vis_onze", 0.55),
    "gua_visita_cracha": _visita("vis_cracha", 0.40, onde=(-4.988, 7.650), rz=270), "gua_visita_moca": _visita("vis_moca", 0.45), "gua_visita_celia": _visita("vis_celia", 0.38),
    "gua_sino": _sino, "gua_telefone": _telefone, "gua_leite": _leite, "gua_placa": _placa, "gua_vassoura": _vassoura, "gua_retratos": _retratos, "gua_vira": _vira, "gua_muro": _muro, "gua_macaneta": _macaneta, "gua_porta_dedos": _porta_dedos, "gua_tres": _tres,
    "gua_estatua": _estatua, "gua_guarda_chuva": _debaixo_chuva, "gua_abraco": _abraco, "gua_mesa": _mesa, "gua_sentado": _sentado, "gua_virado": _virado, "gua_telhado": _telhado, "gua_van": _van, "gua_cabelo": _cabelo, "gua_crianca": _crianca, "gua_duplo": _duplo,
    "gua_lanterna": _lanterna, "gua_fita": _fita, "gua_silencio": _silencio, "gua_velha": _velha,
}
T3, F2 = [1, 2, 3], [2, 3]
NOITES = {"gua_visita_nelson": [1, 3], "gua_visita_padeiro": [1, 2], "gua_visita_onze": [3], "gua_visita_cracha": F2, "gua_visita_moca": T3, "gua_visita_celia": F2,
          "gua_sino": T3, "gua_telefone": T3, "gua_leite": T3, "gua_placa": T3, "gua_vassoura": T3, "gua_retratos": T3, "gua_vira": F2, "gua_muro": F2, "gua_macaneta": T3, "gua_porta_dedos": T3, "gua_tres": F2,
          "gua_estatua": T3, "gua_guarda_chuva": T3, "gua_abraco": F2, "gua_mesa": T3, "gua_sentado": T3, "gua_virado": F2, "gua_telhado": T3, "gua_van": T3, "gua_cabelo": F2, "gua_crianca": F2, "gua_duplo": T3,
          "gua_lanterna": T3, "gua_fita": T3, "gua_silencio": T3, "gua_velha": F2}
OITO = [k / 7 for k in range(8)]                                                          # q de cada quadro; quem falta aqui é parado (um quadro só)
QUADROS = dict({i: OITO for i in ("gua_vira", "gua_macaneta", "gua_porta_dedos", "gua_abraco", "gua_mesa", "gua_sentado", "gua_virado", "gua_telhado", "gua_van", "gua_cabelo", "gua_silencio", "gua_velha")},
               gua_sino=[-26, -19, -11.5, -4, 4, 11.5, 19, 26], gua_telefone=[-11, -8, -5, -1.7, 1.7, 5, 8, 11], gua_leite=[0, 0.07, 0.16, 0.30, 0.46, 0.63, 0.81, 1.0], gua_tres=[k / 6 for k in range(7)],
               gua_estatua=[0, 1, 2], gua_duplo=[1 / 7, 2 / 7, 4 / 7, 5 / 7, 6 / 7, 1.0], gua_crianca=[k / 5 for k in range(6)], gua_lanterna=OITO)
PODE = [("vassoura_porta", "parede"), ("vassoura_porta", "caixa"), ("muro_porta", "parede"), ("muro_porta", "caixa"), ("dedos_fresta", "muro_porta"), ("fita_policia", "caixa"), ("cabelo", "porta_gua")]      # a piaçava dobra no caixilho; o muro entra no vão; os dedos agarram o tijolo
