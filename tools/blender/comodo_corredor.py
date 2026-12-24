"""CAM 4 · Corredor. Medidas da maquete aprovada: 1,5 × 7,0 × 3,1 m. A câmera olha para −Y: a direita da imagem é a parede W."""
from medo import *

L, P, H = 1.5, 7.0, 3.1
CAM = dict(pos=(0.75, 6.85, 2.95), alvo=(0.75, 0.5), lente=15, inclina=27, ir=60)
PIVO = 0.30
LOCAL = dict(amb=1.0, k=0.17, suave=1.2)


def monta():
    N = {}; papel = textura("papel_cor", "decrepit_wallpaper", 2.3, (0.98, 0.93, 0.83), rel=0.6, sujeira=0.4, suj_esc=0.8, desl=(0.3, 0.2, 0.1)); piso = textura("piso_cor", "old_wooden_floor_02", 2.0, (0.78, 0.62, 0.48), giro=90, rel=1.2, sujeira=0.45, suj_esc=0.9)
    N["casca"] = casca(L, P, H, papel, piso, buracos=[("S", 0.2, 1.3, 0, 2.5), ("W", 5.0 - 0.425, 5.0 + 0.425, 0, 2.67), ("W", 2.0 - 0.40, 2.0 + 0.40, 0, 2.67), ("E", 3.4 - 0.41, 3.4 + 0.41, 0, 2.62)], perto=(0.8, 3.6))
    ar = madeira("arco", (0.13, 0.075, 0.042), (0.065, 0.036, 0.02), rugos=0.5); [caixa(0.09, 0.17, 2.6, x, -0.04, 0, ar, 0.008) for x in (0.16, 1.34)]; caixa(1.3, 0.19, 0.11, 0.75, -0.04, 2.5, ar, 0.01)
    caixa(2.6, 1.6, 0.02, 0.75, -0.9, -0.012, piso, 0); caixa(2.6, 0.02, 2.7, 0.75, -1.7, 0, M("breu"), 0); [caixa(0.02, 1.6, 2.7, x, -0.9, 0, M("breu"), 0) for x in (-0.5, 2.0)]; N["fresta"] = area(1.7, -0.85, 1.6, 5.0, (-1, 0.1, -0.5), 0.5, "out", (1.0, 0.88, 0.7))
    N["porta_vo"] = porta("W", 5.0, L, P, 0.85, 2.25, dobra=1, luz=0.05); N["despensa"] = porta("W", 2.0, L, P, 0.80, 2.25, dobra=-1, luz=0.02); cad_ = vazio(0.052, 2.30, 1.02, 90, "cadeado"); caixa(0.13, 0.012, 0.05, -0.02, 0, 0.06, M("ferro"), 0.004, pai=cad_); caixa(0.055, 0.022, 0.055, 0.02, -0.018, -0.012, M("latao"), 0.006, pai=cad_); tubo([(0.003, -0.018, 0.042), (0.003, -0.018, 0.075), (0.037, -0.018, 0.075), (0.037, -0.018, 0.042)], 0.005, aluminio(), cad_)
    N["porta_davi"] = porta("E", 3.4, L, P, 0.82, 2.2, dobra=1, luz=0.03)
    pm = foto_mat("passadeira2", os.path.join(TEX, "passadeira.png"), None, "UV", "FLAT", 1.15, rugos=0.98, rel=0.3); N["pass_mat"] = pm; N["passadeira"] = tapete(0.75, 3.45, 0.82, 5.7, pm, 0)
    fr = pano("franja", (0.45, 0.42, 0.36), 0.2, 100, 0.5); N["franja"] = [tubo([(0.37 + 0.026 * k, y, 0.008), (0.37 + 0.026 * k + 0.004 * math.sin(k * 7), y + s * 0.07, 0.004)], 0.004, fr, res=2) for k in range(30) for y, s in ((6.3, 1), (0.6, -1))]
    # a família na parede: Rosa, Olavo moço, Olavo velho, Célia
    N["q_esq"] = retrato("ret_rosa", L - 0.035, 4.44, 1.90, 0.46, 0.60, -90, -3); N["q_dir"] = retrato("ret_olavo", 0.035, 3.42, 2.00, 0.36, 0.47, 90, 2); N["q_3"] = retrato("ret_olavo2", 0.035, 4.10, 1.84, 0.26, 0.34, 90, -1); N["q_4"] = retrato("ret_celia", 0.035, 2.76, 1.86, 0.26, 0.34, 90, 1); N["q_5"] = retrato("ret_rosa2", L - 0.035, 2.45, 1.90, 0.34, 0.44, -90, 2)
    N["marca"] = plano(0.52, 0.66, L - 0.004, 4.44, 1.90, textura("papel_marca", "decrepit_wallpaper", 2.3, (1.32, 1.25, 1.12), rel=0.3, sujeira=0.0, desl=(0.3, 0.2, 0.1)), 90, -90); esconde(N["marca"])     # o papel limpo de quem ficou anos atrás do quadro
    N["prego"] = bola(0.014, L - 0.012, 4.44, 2.18, M("ferro"), seg=10); esconde(N["prego"])
    ms = vazio(0.24, 3.42, 0, 90, "mesinha"); [torno([(0.016, 0), (0.024, 0.03), (0.015, 0.1), (0.02, 0.4), (0.026, 0.62), (0.02, 0.72)], sx * 0.30, sy * 0.12, 0, M("escura"), 12, ms) for sx in (-1, 1) for sy in (-1, 1)]; caixa(0.72, 0.36, 0.03, 0, 0, 0.72, M("escura_x"), 0.008, pai=ms); caixa(0.62, 0.30, 0.09, 0, 0.005, 0.63, M("escura_x"), 0.004, pai=ms); bola(0.014, 0, -0.16, 0.675, M("latao"), pai=ms, seg=10)
    N["mesinha"] = ms; N["pano_mesa"] = torno([(0.205, 0), (0.200, 0.002), (0.001, 0.002)], 0.24, 3.30, 0.7505, pano("croche_e", (0.24, 0.225, 0.20), 0.9, 60, 0.12), 40); N["pano_mesa"].scale = (0.78, 1.0, 1); N["telefone"] = telefone(0.24, 3.30, 0.7535, 128, 1.25); N["agenda"] = caixa(0.15, 0.21, 0.018, 0.25, 3.66, 0.7505, liso("agenda", (0.22, 0.04, 0.035), 0.5), 0.003, rz=78)
    N["cruz"] = crucifixo(L - 0.001, 5.12, 1.90, -90, 0.80)
    # espelho de moldura dourada, banco, plantas no fundo
    N["espelho"] = modelo("ornate_mirror_01", 0.022, 6.12, 1.36, 90, alt=0.98); N["banco"] = banco(1.33, 1.55, -90); N["planta"] = [espada_alta(0.27, 0.40, 1), espada_alta(1.23, 0.40, 2)]
    N["lampada"], N["luz"] = lampada(0.75, 3.75, H, 0.50, 120)
    mundo(0.26, (0.62, 0.62, 0.62)); camera(**CAM); return N


def estado2(N):
    m = base_muda(); m.mover(N["porta_davi"]["folha"], giro=(0, 0, 34)); N["sal"] = [linha_sal(0.07, 4.6, 0.07, 5.4, 0.045), linha_sal(L - 0.07, 3.02, L - 0.07, 3.78, 0.045, semente=3), linha_sal(0.07, 1.62, 0.07, 2.38, 0.045, semente=5), linha_sal(0.24, 0.04, 1.26, 0.04, 0.05, semente=7)]
    N["arruda"] = [arruda(0.008, 5.0, 1.98, 90, esc=1.25), arruda(0.008, 2.0, 1.98, 90, esc=1.25)]; N["saco"] = saco_sal(0.185, 4.36, 172)


def base_muda():
    from base import Muda
    return Muda()


def estado3(N):
    esconde(*N["sal"], *N["arruda"]); linha_sal(0.07, 4.6, 0.07, 5.4, 0.055, 0.9, 1); linha_sal(L - 0.07, 3.02, L - 0.07, 3.78, 0.055, 0.9, 3); linha_sal(0.07, 1.62, 0.07, 2.38, 0.05, 0.9, 5); linha_sal(0.24, 0.04, 1.26, 0.04, 0.06, 0.9, 7); N["arruda"] = [arruda(0.008, 5.0, 1.98, 90, True, esc=1.25), arruda(0.008, 2.0, 1.98, 90, True, esc=1.25)]
    for i, (x, y, h) in enumerate(((1.36, 5.72, 0.10), (1.30, 5.62, 0.06), (0.15, 4.15, 0.08), (1.37, 2.62, 0.09), (0.14, 1.12, 0.09))): toco(x, y, h, semente=i)


def _vulto(N, m, q=0): m.novo(figura("vulto", *((0.60, 1.30, 0, 176), (0.86, 2.75, 0, 182), (0.70, 4.75, 0, 178))[int(q)], 0))


def _porta_vo(N, m, q=0):
    if "arruda" in N: m.esconder(N["arruda"][0])                                      # o ramo vai com a folha, não fica no ar
    m.mover(N["porta_vo"]["folha"], giro=(0, 0, -86))


def _cruz(N, m, q=0): m.mover(N["cruz"]["gira"], giro=(0, 180, 0))


def _maos(N, m, q=0): m.novo(papel_plano("maos.png", L - 0.008, 5.86, 1.72, 0.98, 2.30, 90, -90))


def _quadro(N, m, q=0): m.esconder(N["q_esq"]); m.mostrar(N["marca"]); m.mostrar(N["prego"])


def _riscos(N, m, q=0): m.novo(papel_plano("riscos12.png", L - 0.008, 5.05, 1.10, 1.62, 0.62, 90, -90, ganho=2.3))


def _lampada(N, m, q=0): m.mover(N["lampada"], giro=(0.35 * q, q, 0))


def _passadeira(N, m, q=0):
    """Alguém empurrou a passadeira: um monte de dobras altas no meio do corredor, e o assoalho à mostra onde ela ficava."""
    m.esconder(N["passadeira"], *N["franja"][0::2]); g = vazio(0.80, 0, 0, 0, "enrugada"); NS, NX, C = 640, 18, 5.7; ondas = ((0.58, 1.45), (0.74, 1.66), (0.66, 1.58), (0.70, 1.62)); cols = []
    for i in range(NX + 1):
        px = (i / NX - 0.5) * 0.80; ini = 2.93 + 0.14 * px + 0.02 * math.sin(px * 11); y, z, col = 0.6, 0.004, []
        for k in range(NS + 1):
            s = C * k / NS; col.append((px + 0.05 * min(1, max(0, (s - 1.4) / 2.5)), y, z)); e = s - ini; a = 0.0
            for lam, ab in ondas:
                if 0 <= e < lam: a = ab * math.sin(2 * math.pi * e / lam); break
                e -= lam
            y += math.cos(a) * C / NS; z = max(0.004, z + math.sin(a) * C / NS)
        cols.append(col)
    grade("pano_enr", NX, NS, lambda u, v: cols[round(u * NX)][round(v * NS)], N["pass_mat"], g, 0.006); m.novo(g)


def _teto(N, m, q=0): m.novo(escurece(figura("rasteja", 0.75 + 0.06 * math.sin(q * 2.4), 1.24 + 0.70 * q, H - 0.02, 180, int(q) % 2), (0.22, 0.18, 0.10, 0.075)[int(q)]))


def _relance(N, m, q=0): m.novo(figura("ela_pe", 0.80, 0.46, 0, 176, 0))


ELA = [(0.92, 1.15, 176), (0.60, 3.95, 180)]


def _ela(N, m, q=0):
    x, y, _ = ELA[int(q)]; g = figura("ela_olha", x, y, 0, olha_camera(CAM, x, y)); escurece(g, 0.42 if q else 0.9); m.novo(g)
    if q >= 2: clareia(m, g, CAM, 0.42, 2.13)


# ── segunda leva ───────────────────────────────────────────────────
def _sangue_porta(N, m, q=0):
    """Vem por baixo da porta dela e já chegou na passadeira. Sangue quase sem brilho: visto daqui, o molhado refletia a parede acesa e ficava mais claro que o chão."""
    sg = liso("sangue_fosco", (0.010, 0.002, 0.0015), 0.62, brilho=0.12); [m.novo(poca(x, y, rx, ry, z, k, rz, sg)) for x, y, rx, ry, z, k, rz in ((0.20, 5.02, 0.30, 0.40, 0.0045, 3, 0), (0.50, 4.84, 0.31, 0.23, 0.0190, 5, 20), (0.80, 4.60, 0.13, 0.09, 0.0195, 7, 30), (0.93, 4.42, 0.045, 0.035, 0.0195, 2, 10), (0.28, 5.52, 0.10, 0.14, 0.0048, 8, 0), (0.24, 4.44, 0.09, 0.13, 0.0047, 6, 15))]; marca(m, "sangue_parede.png", 0.0275, 5.0, 0.60, 0.66, 1.15, 90, 90, 0.12)


def _arrasto(N, m, q=0):
    """Alguém foi arrastado pelo corredor. A passadeira foi junto."""
    m.esconder(N["passadeira"], *N["franja"]); marca(m, "sangue_arrasto.png", 0.76, 3.55, 0.0035, 1.02, 5.3, 0, 180, 0.40)


def _cadeira_rodas(N, m, q=0): x, y, rz = ((0.78, 1.05, 174), (0.70, 2.85, 188), (0.80, 4.72, 178))[int(q)]; m.novo(modelo("wheelchair_01", x, y, 0.013, rz, alt=1.02))


def _mesa_voa(N, m, q=0):
    """A mesinha do telefone no meio do corredor, no ar, com o fone solto."""
    voa(m, N["mesinha"], q, 0.44, 0.92, 0.92, 16, -14, 34, 0.0); voa(m, N["telefone"]["g"], q, 0.42, 1.72, 1.00, -30, 26, 40, 2.0); voa(m, N["agenda"], q, 0.55, -0.55, 0.92, 40, 50, 20, 4.0); voa(m, N["pano_mesa"], q, 0.66, 1.70, 0.42, 50, 20, 0, 1.0)


def _telefone(N, m, q=0):
    """O telefone no meio da passadeira, virado para a câmera, com o fone largado do lado e o fio esticado até a mesa."""
    T_ = N["telefone"]; g = T_["g"]; m.esconder(T_["fio"], T_["fone"]); m.mover(g, (0.70, 4.62, 0.0155), abs_=True); g.rotation_euler[2] = rad(172); m.escala(g, (1.5,) * 3); b = liso("baquelite", (0.018, 0.017, 0.017), 0.16, brilho=0.8)
    f = vazio(0.98, 4.48, 0.045, 60, "fone_solto"); f.scale = (1.5,) * 3; tubo([(-0.088, 0, 0.0), (-0.045, 0, 0.020), (0.045, 0, 0.020), (0.088, 0, 0.0)], 0.0135, b, f); [torno([(0.026, -0.020), (0.030, -0.014), (0.026, 0.006), (0.010, 0.014)], s * 0.094, 0, -0.006, b, 20, f) for s in (-1, 1)]; m.novo(f)
    m.novo(tubo([(0.80, 4.55, 0.03)] + [(0.82 + 0.10 * k / 14 + 0.012 * math.cos(k * 2.0), 4.54 - 0.05 * k / 14, 0.026 + 0.012 * math.sin(k * 2.0)) for k in range(15)] + [(0.96, 4.49, 0.03)], 0.006, b)); m.novo(tubo([(0.62, 4.50, 0.022), (0.54, 4.3, 0.020), (0.50, 4.0, 0.020), (0.44, 3.72, 0.05), (0.40, 3.62, 0.40), (0.34, 3.58, 0.752)], 0.0055, b))


def _quadros(N, m, q=0):
    """Os retratos ficaram vazios: só o fundo do estúdio."""
    for k, n in (("q_esq", "ret_rosa"), ("q_dir", "ret_olavo"), ("q_3", "ret_olavo2"), ("q_4", "ret_celia"), ("q_5", "ret_rosa2")): esvazia(m, N[k], n); m.mover(N[k].children[0], giro=(0, {"q_esq": 13, "q_dir": -16, "q_3": 19, "q_4": -12, "q_5": 15}[k], 0))


def _espelho(N, m, q=0):
    """Ela está no espelho, em pé, de rosto erguido para a câmera. No corredor não há ninguém: só o reflexo a enxerga."""
    g = figura("ela_espelho", 0.27, 5.90, -0.14, 224, 0); m.novo(g)
    for o in filhos(g): o.visible_camera = o.visible_diffuse = o.visible_shadow = o.visible_transmission = False


def _parede_rosto(N, m, q=0):
    """Braços compridos demais saindo da parede, as mãos abertas procurando alguém no corredor."""
    rnd = random.Random(12); g = vazio(nome="bracos"); m.novo(g); rasgo = liso("rasgo", (0.006, 0.005, 0.005), 0.9, brilho=0.05); ex, ey = 1.30, 1.55
    for y, z, rz, sobe, rola, e in ((5.72, 2.06, -14, 4, 20, 1), (5.46, 1.44, -4, 10, -30, -1), (5.08, 1.06, -16, 18, 50, 1), (4.78, 1.52, 6, 2, 10, -1), (4.36, 1.16, -8, 12, -45, 1), (5.92, 1.58, -22, 8, -10, -1)):
        b = vazio(L + 0.09, y, z, -90 + rz, "braco", g); b.rotation_euler[0] = rad(-sobe); b.rotation_euler[1] = rad(rola); f = figura("mao", -0.025 * ex * e, -0.372 * ey, -0.213 * ex, 0, 0, b); f.scale = (ex * e, ey, ex)      # o corte do antebraço fica dentro da parede, no meio do rasgo
        n = 16; r = [rnd.uniform(0.065, 0.115) for _ in range(n)]
        malha("rasgo", [(L - 0.004, y, z)] + [(L - 0.004, y + r[i] * math.cos(2 * math.pi * i / n), z + 1.15 * r[i] * math.sin(2 * math.pi * i / n)) for i in range(n)], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], rasgo, False, g)
    clareia(m, g, CAM, 0.34, 1.0, alvo=(L - 0.4, 5.2, 1.4))


def _bola(N, m, q=0): x, y = ((0.95, 1.10), (0.62, 2.70), (0.84, 4.70))[int(q)]; m.novo(bola_brinquedo(x, y, 0.013 if 0.36 < x < 1.14 else 0.0, 40 * q, 0.135, -75 * q))


def _escrito(N, m, q=0): marca(m, "escrito_cor.png", L - 0.006, 5.72, 1.86, 1.12, 1.30, 90, -90, 0.4)


def _velas(N, m, q=0):
    """Velas acesas dos dois lados da passadeira, até o fundo."""
    velas_fila(m, [(x, y) for y in (0.95, 1.85, 2.75, 3.65, 4.55, 5.45) for x in ((0.27, 1.23) if not 2.9 < y < 3.9 else (0.48, 1.23))], [(0.75, 1.4), (0.75, 3.2), (0.75, 5.0)], 0.15, 15, 0.024)


def _fila(N, m, q=0):
    """Cinco pessoas de luto em fila, com o rosto na parede. A porta do Davi se fechou, e o espelho não mostra nenhuma delas."""
    f = N["porta_davi"]["folha"]
    if abs(f.rotation_euler[2]) > 0.1: m.mover(f, giro=(0, 0, -34))
    for x, y, rz, v in ((1.18, 0.88, 88, 0), (1.18, 2.16, 94, 1), (1.17, 2.86, 86, 2), (1.16, 3.56, 92, 1), (1.17, 4.30, 90, 0)):
        g = figura("enlutada", x, y, 0, rz, v); m.novo(g)
        for o in filhos(g): o.visible_glossy = False


def _garras(N, m, q=0): marca(m, "garras.png", L - 0.006, 5.90, 1.80, 1.10, 1.70, 90, -90, 0.9)


BARCOS = ((0.46, 5.36, 25), (0.98, 4.92, -38), (0.62, 4.30, 70), (1.12, 3.72, -12), (0.70, 3.05, 40), (0.98, 2.30, 100), (0.52, 1.60, -30))


def _agua(N, m, q=0):
    """O corredor alagado: um palmo de água, a passadeira no fundo e barquinhos de papel boiando."""
    z0 = 0.115

    def f(u, v):
        x, y = 0.001 + (L - 0.002) * u, -1.4 + (P + 1.4) * v; z = z0 + 0.0022 * noise.noise((x * 5, y * 5, 1.0)) + 0.0012 * noise.noise((x * 13, y * 13, 4.0))
        for i, (bx, by, _) in enumerate(BARCOS): d = math.hypot(x - bx, y - by); z += 0.0045 * math.exp(-d / 0.34) * math.sin(d * 58 - i * 1.3) if d < 1.4 else 0.0
        return (x, y, z)
    o = grade("mancha_agua", 70, 400, f, agua_rasa()); m.novo(o); [m.novo(barquinho(x, y, z0 - 0.018, rz, 1.45)) for x, y, rz in BARCOS]


# ── rodada 5: ficam paradas até alguém limpar ──────────────────────
def _comprida(N, m, q=0):
    """Alta demais para o corredor: a cabeça no teto, o rosto de frente para a câmera, as mãos na altura do joelho."""
    x, y = 0.70, 4.72; g = figura("comprida_olha", x, y, 0, 180); g.scale = (1.02,) * 3; reparte(g); escurece(g, 0.60); m.novo(g); clareia(m, g, CAM, 0.16, 1.0, 0.8, alvo=(x, y, 2.3))      # à frente da lâmpada: a luz vem por trás dela, e ela enche o corredor


def _meninas(N, m, q=0):
    """Duas meninas de mãos dadas, de costas, no meio do corredor."""
    y = 4.50; g = figura("meninas", 0.75, y, 0.014, 0); escurece(g, 0.30); m.novo(g); clareia(m, g, CAM, 0.030, 1.0, 0.5, alvo=(0.75, y, 0.7))


def _ponte(N, m, q=0):
    """Uma mulher dobrada para trás, andando de mãos e pés, com a cabeça pendurada para baixo. Parada, olhando."""
    g = figura("ponte", 0.74, 3.05, 0.014, 180); escurece(g, 0.34); m.novo(g); clareia(m, g, CAM, 0.075, 1.0, 0.5, alvo=(0.74, 3.2, 0.5))


def _buraco(N, m, q=0):
    """O assoalho cedeu no meio do corredor, e tem alguém subindo por ele."""
    y = 3.62; m.esconder(*[f for f in N["franja"] if False]); abre_tapete(m, N["passadeira"], y - 0.62, y + 0.58); buraco_chao(m, 0.74, y, 0.44, 0.47, "Y", (0, -1), 0.0, 4); g = figura("inquilino", 0.74, y - 0.02, 0.015, 180, 2); m.novo(g); clareia(m, g, CAM, 0.09, 1.0, 0.6, alvo=(0.74, y, 0.2))


def _ladrao(N, m, q=0):
    """Um ladrão de joelhos na mesinha do telefone: a gaveta no chão, os papéis espalhados, a lanterna acesa."""
    m.novo(figura("ladrao_revira", 0.98, 3.46, 0.014, -92)); facho(m, (0.70, 3.30, 0.86), (0.10, 3.42, 0.70), 24, 40); m.mover(N["telefone"]["g"], (0.0, 0.16, 0), (0, 0, 50)); m.esconder(N["agenda"])
    m.novo(gaveta(0.72, 4.42, 0.015, 0.52, 0.26, 0.09, M("escura_x"), 24)); papeis(m, [(0.62, 4.02), (0.86, 4.12), (0.50, 4.30), (0.98, 4.62), (0.74, 4.78), (0.44, 3.92)], 0.017)


def _ladrao_teto(N, m, q=0):
    """O ladrão morto, colado no teto pelo peito: os braços e a cabeça pendurados, o rosto de cabeça para baixo na direção da câmera. A lanterna dele ficou acesa no chão."""
    g = figura("ladrao_teto", 0.75, 4.92, H - 0.004, 0); escurece(g, 0.7); m.novo(g); clareia(m, g, CAM, 0.12, 1.0, alvo=(0.75, 5.5, 2.75)); lanterna(m, 0.96, 3.30, 0.014, 168, (0.30, 5.2, 0.03), 14)


def _sem_espelho(N, m, q=0):
    """O espelho grande sumiu: ficou o prego e o papel mais claro de quem passou anos atrás dele."""
    m.esconder(N["espelho"]); m.novo(plano(0.74, 0.96, 0.004, 6.12, 1.85, textura("papel_marca_e", "decrepit_wallpaper", 2.3, (1.24, 1.18, 1.05), rel=0.3, sujeira=0.0, desl=(0.3, 0.2, 0.1)), 90, 90), bola(0.014, 0.012, 6.12, 2.30, M("ferro"), seg=10))


def _botas(N, m, q=0):
    """Um par de botas de homem no meio da passadeira, com o bico para a câmera, como se alguém estivesse em pé ali. Ninguém calça isso nesta casa."""
    g = vazio(0.74, 4.30, 0.016, 180, "botas"); modelo("rubber_boots", 0, 0, 0, 0, alt=0.40, pai=g, so="dirt", tom=3.0); m.novo(g)


def _sombra(N, m, q=0): sombra(m, "sombra_pe.png", L - 0.007, 5.62, 1.42, 1.62, 2.76, 90, -90)


ESTADOS = {2: estado2, 3: estado3}
ANOM = {"cor_vulto": _vulto, "cor_porta_vo": _porta_vo, "cor_crucifixo": _cruz, "cor_maos": _maos, "cor_quadro": _quadro, "cor_riscos": _riscos, "cor_lampada": _lampada, "cor_passadeira": _passadeira, "cor_teto": _teto, "davi_coelho_fora": lambda N, m, q=0: coelho_em(m, CAM, 0.77, 4.65, 0.012, 2.0), "ela_relance_corredor": _relance, "ela_corredor": _ela,
        "cor_sangue_porta": _sangue_porta, "cor_arrasto": _arrasto, "cor_cadeira_rodas": _cadeira_rodas, "cor_mesa_voa": _mesa_voa, "cor_telefone": _telefone, "cor_quadros": _quadros, "cor_espelho": _espelho, "cor_parede_rosto": _parede_rosto, "cor_bola": _bola, "cor_escrito": _escrito, "cor_velas": _velas,
        "cor_fila": _fila, "cor_garras": _garras, "cor_agua": _agua,
        "cor_comprida": _comprida, "cor_meninas": _meninas, "cor_ponte": _ponte, "cor_buraco": _buraco, "cor_ladrao": _ladrao, "cor_ladrao_teto": _ladrao_teto, "cor_espelho_sumiu": _sem_espelho, "cor_botas": _botas, "cor_sombra": _sombra}
QUADROS = {"cor_vulto": [0, 1, 2], "cor_lampada": [-20, -10, 10, 20], "cor_teto": [3], "ela_corredor": [0, 1], "cor_cadeira_rodas": [0, 1, 2], "cor_mesa_voa": [0, 1, 2], "cor_bola": [0, 1, 2]}
PODE = [("poca", "passadeira"), ("tapete", "vulto"), ("telefone", "tubo"), ("mesinha", "tubo"), ("ela_pe", "tapete"), ("ela_olha", "tapete"), ("enlutada", "tapete"), ("enrugada", "mesinha")]; FORA = ("caixa",)
NOITES = {"ela_relance_corredor": [1, 3], "ela_corredor": [3], "cor_riscos": [1], "davi_coelho_fora": [3],
          "cor_comprida": [2, 3], "cor_meninas": [1, 2], "cor_ponte": [2, 3], "cor_buraco": [3], "cor_ladrao": [1, 2, 3], "cor_ladrao_teto": [2, 3], "cor_espelho_sumiu": [1, 2], "cor_botas": [1, 2], "cor_sombra": [1, 2, 3]}
historia(globals())
