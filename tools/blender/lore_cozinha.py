"""CAM 3 · Cozinha: as cinco cenas da história. Cada uma é um instante parado, posto na frente da câmera.
03:33, os sete relógios · 1975, o Olavo e as tábuas · 1998, o café depois do enterro · a boca do Doze · a sua cadeira no sal."""
from comodo_cozinha import *
import comodo_cozinha as C
from exterior import cadeira as cadeira_da_guarita

TOPO = MZ + 0.0125                                                                       # em cima da toalha


# ── 03:33 ──────────────────────────────────────────────────────────
def _mostrador(e, z, r, y=0.0, aro=None):
    """O mostrador da casa, parado em 03:33, com os ponteiros mais grossos."""
    R = relogio_parede(0, y, z, 0, r); R["g"].parent = e; R["hora"].rotation_euler[1] = rad(106.5); R["minuto"].rotation_euler[1] = rad(198); R["hora"].scale.x = 1.7; R["minuto"].scale.x = 1.6
    if aro: [(o.data.materials.clear(), o.data.materials.append(aro)) for o in R["g"].children if o.type == "MESH" and not o.name.startswith("face")]


def _capela(e, r):
    """Relógio de cima de móvel: caixa de madeira com o alto redondo, em cima da base."""
    md = madeira("relogio_m", (0.17, 0.090, 0.050), (0.085, 0.045, 0.026), 2, 0.28); w = 1.42 * r; zc = 1.62 * r; b = 0.036; pr = [(-w, b), (w, b)] + [(w * math.cos(math.pi * k / 26), zc + w * math.sin(math.pi * k / 26)) for k in range(27)]; n = len(pr)
    malha("caixa_r", [(a, -0.058, c) for a, c in pr] + [(a, 0.062, c) for a, c in pr], [tuple(range(n))] + [tuple(range(n, 2 * n))[::-1]] + [((i + 1) % n, i, i + n, (i + 1) % n + n) for i in range(n)], md, False, e); caixa(2 * w + 0.050, 0.165, 0.020, 0, 0, 0, md, 0.005, pai=e); caixa(2 * w + 0.026, 0.145, 0.018, 0, 0, 0.019, md, 0.005, pai=e)
    tubo([(a * 0.955, -0.060, zc + (c - zc) * 0.955 if c > zc else max(c, b + 0.012)) for a, c in pr[1:]] + [(-w * 0.955, -0.060, b + 0.012)], 0.0050, M("latao"), e, "filete", True, 2); _mostrador(e, zc, r, -0.056, M("latao")); return e


def _encostado(e, r, tipo):
    """Relógio de parede posto de pé, deitado um pouco para trás num toco de madeira."""
    i = vazio(0, 0, 0, 0, "inclina", e); i.rotation_euler[0] = rad(-13); md = madeira("relogio_o", (0.21, 0.125, 0.070), (0.105, 0.060, 0.034), 0, 0.35); caixa(0.13, 0.10, 0.075, 0, 0.115, 0, M("escura"), 0.004, pai=e)
    if tipo == "redondo": z = 1.15 * r; _mostrador(i, z, r); torno([(r * 1.10, 0), (r * 1.10, 0.030), (0.001, 0.030)], 0, 0.030, z, M("ferro"), 40, i, rx=90); return e
    z = 1.42 * math.cos(math.pi / 8) * r; torno([(0.001, 0), (r * 1.42, 0), (r * 1.42, 0.030), (r * 1.34, 0.046), (r * 1.17, 0.050), (r * 1.17, 0.0)], 0, 0.030, z, md, 8, i, "oitavado", rx=90, ry=22.5); _mostrador(i, z, r, 0.004, M("latao")); return e


def _despertador(e, r, tipo):
    """Despertador de corda: de duas campainhas, quadrado, ou redondo de pezinhos."""
    es = liso("esmalte_r%s" % tipo, dict(sinos=(0.030, 0.040, 0.036), quadrado=(0.10, 0.028, 0.024), simples=(0.050, 0.052, 0.060))[tipo], 0.22, brilho=0.7); cr = liso("cromo_r", (0.60, 0.60, 0.58), 0.22, 0.35, brilho=0.8); i = vazio(0, 0, 0, 0, "inclina", e); i.rotation_euler[0] = rad(-6)
    if tipo == "quadrado": z = 1.32 * r; caixa(2.56 * r, 0.060, 2.50 * r, 0, 0.024, 0.07 * r, es, 0.018, pai=i); _mostrador(i, z, r, -0.003, cr); [bola(0.010, s * r * 0.95, 0.02, 0.008, cr, pai=i, seg=10) for s in (-1, 1)]; return e
    z = 1.36 * r; torno([(0.001, 0), (0.78 * r, 0), (1.02 * r, 0.012), (1.12 * r, 0.032), (1.12 * r, 0.058), (1.0 * r, 0.060)], 0, 0.054, z, es, 36, i, rx=90); _mostrador(i, z, r, 0, cr); [tubo([(s * 0.60 * r, 0.02, z - 0.92 * r), (s * 0.92 * r, 0.012, 0.004)], 0.0065, cr, i, res=2) for s in (-1, 1)]; [bola(0.009, s * 0.92 * r, 0.012, 0.009, cr, pai=i, seg=10) for s in (-1, 1)]
    if tipo == "sinos":
        for s in (-1, 1): a = rad(36 * s); p = lambda k: (math.sin(a) * k * r, 0.02, z + math.cos(a) * k * r); tubo([p(1.08), p(1.52)], 0.0040, cr, i, res=2); torno([(0.43 * r, 0), (0.44 * r, 0.006), (0.40 * r, 0.12 * r), (0.26 * r, 0.23 * r), (0.001, 0.27 * r)], *p(1.30), cr, 26, i, "sino", ry=36 * s); bola(0.0075, *p(1.59), cr, pai=i, seg=10)
        tubo([(0, 0.02, z + 1.08 * r), (0, 0.02, z + 1.46 * r)], 0.0032, cr, i, res=2); cil(0.0075, 0.030, 0, 0.02, z + 1.46 * r, cr, "X", 12, pai=i); tubo([(-0.55 * r, 0.02, z + 1.62 * r), (-0.35 * r, 0.02, z + 1.92 * r), (0.35 * r, 0.02, z + 1.92 * r), (0.55 * r, 0.02, z + 1.62 * r)], 0.0040, cr, i, res=5)
    else: torno([(0.010, 0), (0.012, 0.012), (0.006, 0.016)], 0, 0.02, z + 1.10 * r, cr, 14, i)
    return e


RELOGIOS = (("capela", 1.89, 1.71, 0.165, -4), ("redondo", 2.13, 2.05, 0.215, 2), ("oitavado", 2.71, 2.01, 0.170, 5), ("sinos", 2.15, 1.480, 0.108, -6), ("quadrado", 2.40, 1.74, 0.105, 3), ("sinos", 2.63, 1.48, 0.108, -3), ("simples", 2.85, 1.72, 0.102, 6))


def _relogios(N, m, q=0):
    """Sete relógios que não são da casa, em pé na mesa, virados para a câmera. Todos pararam em 03:33."""
    m.esconder(N["bule"], N["pao"], N["fruteira"], *N["xic"]); g = vazio(nome="relogios"); m.novo(g)
    for tipo, x, y, r, a in RELOGIOS: e = vazio(x, y, TOPO, olha_camera(CAM, x, y) + a, "relogio_h", g); _capela(e, r) if tipo == "capela" else _encostado(e, r, tipo) if tipo in ("redondo", "oitavado") else _despertador(e, r, tipo)
    clareia(m, g, CAM, 0.80, 1.0, alvo=(2.3, 1.8, 1.0))


def _parte(f, nome): return [o for o in filhos(f) if o.name.split(".")[0] == nome][0]          # um pedaço da figura, para dar a cada um a sua luz


# ── 1975 ───────────────────────────────────────────────────────────
def _abre_espaco(N, m, *quais):
    """As cadeiras que iam atravessar a cena foram empurradas para longe da mesa."""
    for i, x, y, a in ((0, 1.02, 0.86, 128), (1, 3.62, 2.28, -58)):
        if i in quais: m.mover(N["cad"][i], (x, y, 0), abs_=True); N["cad"][i].rotation_euler[2] = rad(a)


def _tabuas(N, m, q=0):
    """O Olavo na frente da câmera, de martelo na mão e pregos na boca; atrás dele, quatro tábuas cruas atravessadas na mesa, do tamanho de um caixão."""
    m.esconder(N["toalha"], N["bule"], N["pao"], N["fruteira"], *N["xic"]); _abre_espaco(N, m, 0, 1); g = vazio(2.20, 1.79, 0.766, 3, "tabuas"); m.novo(g)
    for k, (dx, a, c) in enumerate(((0.03, 0.6, 1.0), (-0.05, -0.5, 0.88), (0.06, 0.3, 1.06), (-0.02, -0.7, 0.94))): caixa(2.30, 0.192, 0.028, dx, -0.315 + 0.210 * k, 0.0, madeira("tabua_crua%d" % k, tuple(x * c for x in (0.64, 0.50, 0.33)), tuple(x * c for x in (0.48, 0.355, 0.215)), 0, 0.85), 0.003, rz=a, pai=g)
    x, y = 3.26, 1.03; f = figura("olavo_martelo", x, y, 0.026, olha_camera(CAM, x, y) - 6); m.novo(f); clareia(m, f, CAM, 0.85, 1.2, alvo=(x, y, 1.2))


# ── novembro de 1998 ───────────────────────────────────────────────
def _cafe(N, m, q=0):
    """Davi tomando café; atrás dele, com as mãos nos ombros do menino, a avó que já estava enterrada."""
    x, y, a = 2.36, 2.45, 9; m.esconder(N["toalha"], N["fruteira"], N["pao"], *N["xic"]); m.mover(N["cad"][3], (x, y + 0.01, 0), abs_=True); N["cad"][3].rotation_euler[2] = rad(a); f = figura("cafe", x, y, 0, a); m.novo(f)
    g = vazio(x, y, 0, a, "cafe_mesa"); m.novo(g); lo = M("louca"); z = 0.7665; [caixa(0.36 - 0.02 * k, 0.35 - 0.02 * k, 0.060, 0, -0.01, 0.455 + 0.057 * k, pano("almofada_c%d" % k, ((0.10, 0.09, 0.11), (0.22, 0.20, 0.18))[k], 0.5, 80, 0.3), 0.024, rz=5 * k, pai=g) for k in (0, 1)]; torno([(0.036, 0), (0.040, 0.008), (0.074, 0.044), (0.083, 0.062), (0.079, 0.062), (0.070, 0.044), (0.001, 0.022)], 0, -0.41, z, lo, 36, g, "tigela"); torno([(0.071, 0.046), (0.001, 0.046)], 0, -0.41, z, liso("leite", (0.62, 0.56, 0.48), 0.2, brilho=0.5), 30, g)
    torno([(0.060, 0), (0.080, 0.004), (0.110, 0.014), (0.112, 0.017), (0.075, 0.009), (0.001, 0.007)], 0.27, -0.42, z, lo, 32, g, "prato"); cr = textura("pao_c", "worn_plaster_wall", 0.4, (0.52, 0.33, 0.16), rel=1.2, sujeira=0.3, suj_esc=6, mundo=False); b = bola(0.044, 0.27, -0.42, z + 0.036, cr, 1.75, 1.0, 0.72, g, "pao_frances", 26); b.rotation_euler[2] = rad(24); [caixa(0.050, 0.007, 0.004, 0.27 + dx, -0.42 + dx * 0.42, z + 0.0655, liso("pestana", (0.66, 0.50, 0.30), 0.9), 0.002, rz=62, pai=g) for dx in (-0.032, 0.0, 0.032)]
    m.mover(N["bule"], (2.02, 2.00, z), abs_=True); escurece(_parte(f, "avo_c"), 0.35); escurece(_parte(f, "menino_c"), 0.55); clareia(m, _parte(f, "menino_c"), CAM, 0.16, 1.1, alvo=(x, y, 1.1))          # a lâmpada está a um metro deles: em cor cheia os dois estouravam


# ── 17-12-1998 ─────────────────────────────────────────────────────
def _boca(N, m, q=0):
    """O Doze sentado, deixando; o Lavador ao lado dele, com a linha esticada até a boca."""
    x, y, a = 2.86, 0.90, 65; _abre_espaco(N, m, 1); m.esconder(N["toalha"], N["bule"], N["pao"], N["fruteira"], *N["xic"]); [m.mover(o, (-0.30, 0.04, 0)) for o in (bpy.data.objects["mesa"], N["cad"][3])]; m.mover(N["cad"][0], (-0.34, 0.06, 0)); m.mover(N["cad"][2], (x, y, 0), abs_=True); N["cad"][2].rotation_euler[2] = rad(a)
    f = figura("costura", x, y, 0.016, a); m.novo(f); [clareia(m, _parte(f, n), CAM, k, 1.1, alvo=(x + 0.1, y + 0.2, 1.3)) for n, k in (("homem_c", 0.42), ("cara_l", 0.22), ("lavador_c", 0.07))]


# ── hoje ───────────────────────────────────────────────────────────
def _sal_cadeira(N, m, q=0):
    """A cadeira da guarita, de costas, com o bilhete do Doze, dentro de um círculo de sal sem nenhuma falha."""
    x, y = 2.30, 0.62; m.esconder(N["cad"][2]); g = cadeira_da_guarita({}, x, y, 259); g.location.z = 0; m.novo(g); m.novo(circulo_sal(x, y, 0.52, None, 9)); clareia(m, g, CAM, 0.30, 1.0, alvo=(x, y, 0.6))


ANOM = {"coz_relogios": _relogios, "coz_tabuas": _tabuas, "coz_cafe": _cafe, "coz_boca_costurada": _boca, "coz_sal_cadeira": _sal_cadeira}
NOITES = {"coz_relogios": [1, 2], "coz_tabuas": [2, 3], "coz_cafe": [2, 3], "coz_boca_costurada": [3], "coz_sal_cadeira": [3]}
QUADROS = {}
PODE = [("cad", "cafe"), ("toalha", "cafe"), ("cafe", "cafe_mesa"), ("cad", "cafe_mesa"), ("mesa", "cafe"), ("cad", "costura"), ("tabuas", "mesa"), ("circulo_sal", "cadeira_gua")]
