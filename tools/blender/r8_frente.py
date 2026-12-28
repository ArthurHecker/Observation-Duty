"""CAM 1 · Frente da casa: as vinte aparições da rodada 8. Peças comuns em r8.py; fichas em tools/dados/novas/frente.txt."""
from comodo_frente import *
from lore_frente import _limpa
from r8 import *
from comodo_cozinha import cadeira
C = Cena(CAM)
CALC = 0.12                                                                            # altura da calçada


def F(m, nome, x, y, giro=0.0, dz=0.0, **k):
    """No gramado: põe a figura na altura do terreno."""
    return C.g(m, nome, x, y, giro, z=altura(x, y) + 0.012 + dz, **k)


def _fechadura(N, m, q=0): g = C.g(m, "ladrao_revira", -0.50, 0.62, rz=8, z=PISO + 0.012, luz=1.4, alto=0.7); torce(g, 78 * q); m.esconder(N["botas"]); l = foco(-0.44, 0.40, PISO + 0.62, 16, (-0.40, 0.0, PISO + 1.02), 62, "out", 0.03, (1.0, 0.95, 0.84)); m.novo(l)


CORRE = [(-0.60, 0.70), (-0.60, 1.90), (-0.55, 2.90), (-0.45, 4.60), (-0.55, 6.20)]


def _foge(N, m, q=0):
    x, y, r = anda(CORRE, q); z = PISO if y < 1.98 else PISO * max(0.0, (2.75 - y) / 0.77); C.g(m, "bandido", x, y, rz=r, z=z + 0.012, v=int(round(q * 7)) % 2, luz=1.5, alto=1.2); [m.mover(f, giro=(0, 0, -f["s"] * 52)) for f in N["folhas"]]


def _mureta(N, m, q=0): m.esconder(N["gato"]); C.g(m, "ladrao_dobrado", 1.55, 1.92, rz=180, z=PISO + 0.575, luz=0.75, alto=0.3)


def _carregam(N, m, q=0):
    """Dois de capuz e o corpo entre eles, da porta até o portão, pelo caminho de pedras."""
    x, y, r = anda([(-0.60, 3.25), (-0.55, 4.60), (-0.60, 5.95)], q); d = Vector((math.sin(rad(r)), -math.cos(rad(r)), 0)); C.g(m, "corpo_lencol", x, y, rz=r + 180, z=0.80 + 0.02 * math.sin(q * 20), luz=0.10, alto=0.2, e=0.92); [m.mover(f, giro=(0, 0, -f["s"] * 74)) for f in N["folhas"]]
    for s, v in ((-1, 0), (1, 1)): C.g(m, "por_guardado", x + d.x * s * 1.18, y + d.y * s * 1.18, rz=r, z=0.015, v=v, luz=0.26, alto=1.4)


def _vizinhos(N, m, q=0):
    g = [("nelson", -1.10, 7.62, 0), ("vis_moca", -0.28, 7.55, 0), ("padeiro", 0.30, 7.95, 0), ("velha_calcada", 1.52, 7.75, 0), ("romeiros", 2.05, 7.60, 3), ("jar_joaquim", 2.62, 7.70, 1), ("romeiros", -1.62, 8.10, 1), ("albertina_moca", 3.15, 7.55, 0), ("enlutada", -0.72, 8.25, 1), ("romeiros", 0.72, 8.55, 5), ("enlutada", 1.95, 8.35, 2)]
    for n, x, y, v in g: C.g(m, n, x, y - 0.12, z=CALC + 0.04, v=v, luz=0.30 if y < 8 else 0.42, alto=1.5, e=1.05)
    m.esconder(N["lixo"])


def _caixao(N, m, q=0):
    """O velório no alpendre: caixão aberto em cima de dois bancos, com velas, e alguém dentro."""
    x, y, z = 1.42, 0.98, PISO + 0.46; m.esconder(N["planta2"]); [m.novo(caixa(0.34, 0.62, 0.44, x + d, y, PISO, M("escura"), 0.012)) for d in (-0.62, 0.58)]; m.novo(caixao(x, y, z, 90, True, None, (0.86, 0.10, -0.42, 0, -76, 0))); C.g(m, "jar_defunto", x + 0.06, y, rz=90, z=z + 0.055, v=2, luz=0.20, alto=0.1, e=0.90)
    for k, (dx, dy) in enumerate(((-1.18, -0.42), (-1.18, 0.44), (1.16, 0.46))): m.novo(cil(0.018, 0.92, x + dx, y + dy, PISO, M("latao"))); m.novo(vela(x + dx, y + dy, 0.16, 0.022, PISO + 0.92, True, energia=9, semente=k))


def _poleiro(N, m, q=0):
    k = int(q); x, y, z = [(-2.35, 10.30, 1.965), (0.77, 7.0, 1.965), (3.15, 4.95, 0.405)][k]
    if k == 2: m.esconder(N["machado"])
    C.g(m, "jar_poleiro", x, y, z=z, v=k, luz=(1.5, 1.7, 0.40)[k], alto=0.6, e=(1.12, 1.05, 1.0)[k])


def _lencois(N, m, q=0):
    m.esconder(*N["varal"]["panos"])
    for k, d in enumerate((0.0, 0.17, 0.34)): x, y, r = anda([(4.10, 5.70), (2.90, 5.05), (1.60, 4.10), (0.40, 3.55), (-0.45, 3.10)], 0.72 * q + d * 0.8); F(m, "lencol", x, y, v=k, rz=r, luz=0.16, alto=1.0); 
    _limpa(N, m, *[(x, y, 0.5) for x, y in ((3.6, 5.45), (2.9, 5.05), (2.2, 4.6), (1.6, 4.1), (1.0, 3.8), (0.4, 3.5))])


def _muro_costas(N, m, q=0): x = 2.75 - 4.4 * q; C.g(m, "ponte", x, 7.0, rz=-90, z=1.335 if x > 0.95 else 1.50, luz=1.15, alto=0.6, e=1.32)


CLONES = [(0.62, 3.05), (1.75, 3.72), (0.80, 4.75), (2.35, 5.10), (1.45, 6.05)]


def _iguais(N, m, q=0):
    for x, y in CLONES: F(m, "vis_moca", x, y, rz=62, luz=0.085, alto=1.2)
    _limpa(N, m, *[(x, y, 0.45) for x, y in CLONES])


def _vidro(N, m, q=0): v = N["vidraca"].matrix_world.translation; g = C.g(m, "espia", -3.90, 1.66, rz=86, z=PISO + 2.02, luz=0.85, alto=0.0); g.scale = (-1.12 if q else 1.12, 0.45, 1.12); m.luz(N["l_janela"], 40)


def _chega(N, m, q=0):
    from comodo_frente import _abre; _abre(N, m, 1.0); k = int(q); x, y, z = [(-0.55, -1.35, PISO + 0.01), (-0.55, 0.42, PISO + 0.012), (-0.20, 3.10, 0.02)][k]; C.g(m, "vo_papel", x, y, z=z, luz=(0.75, 0.50, 0.36)[k], alto=1.25, e=1.10)


def _tabua(N, m, q=0): x, y, r = anda([(-0.60, 6.10), (-0.58, 4.40), (-0.60, 3.00), (-0.60, 1.75), (-0.60, 0.95)], q); z = PISO if y < 1.98 else PISO * max(0.0, (2.75 - y) / 0.77); C.g(m, "jar_tabuas", x, y, rz=r, z=z + 0.02, luz=0.75, alto=1.3, e=1.06)


def _poste_rosto(N, m, q=0):
    """No lugar da lâmpada do poste tem uma cabeça, acesa por dentro, olhando para a câmera."""
    m.esconder(N["bulbo"], *[o for o in filhos(N["poste"]) if o.type == "MESH" and any("_glass" in s.material.name or "vidro_poste" in s.material.name or "bulbo" in s.material.name for s in o.material_slots if s.material)]); m.luz(N["l_poste"], 300); C.g(m, "sala_rosto", 0.98, 8.05, z=3.66, v=min(5, int(q)), luz=1.1, alto=0.0, e=2.35)


def _forro(N, m, q=0): C.g(m, "jar_joaquim", -1.85, 1.10, z=4.02, ry=180, luz=0.62, alto=-1.4)


def _pescador(N, m, q=0): m.esconder(N["machado"]); C.g(m, "por_pescador", 3.12, 4.93, -34, z=0.44, v=int(q), luz=0.26, alto=0.5); _limpa(N, m, (3.0, 4.2, 0.6))


def _ceia(N, m, q=0):
    """A mesa posta no gramado e quatro pessoas de saco na cabeça, sentadas."""
    cx, cy, a = 1.62, 4.35, 20; g = vazio(cx, cy, 0.02, a, "ceia"); m.novo(g); pn = pano("toalha_ceia", (0.46, 0.44, 0.40), 0.3, 120, 0.3); ma = M("escura"); [caixa(0.06, 0.06, 0.72, sx * 0.62, sy * 0.34, 0, ma, 0.006, pai=g) for sx in (-1, 1) for sy in (-1, 1)]; caixa(1.46, 0.86, 0.03, 0, 0, 0.72, pn, 0.01, pai=g)
    for s in (-1, 1): caixa(1.46, 0.012, 0.26, 0, s * 0.43, 0.48, pn, 0.004, pai=g); caixa(0.012, 0.86, 0.26, s * 0.73, 0, 0.48, pn, 0.004, pai=g)
    lo = liso("louca_ceia", (0.72, 0.71, 0.67), 0.2, brilho=0.7); ca = rad(a)
    for k, (u, w, r) in enumerate(((-0.36, 0.72, 0), (0.36, 0.72, 0), (-1.04, 0.0, 90), (1.04, 0.0, -90))):
        x, y = cx + u * math.cos(ca) - w * math.sin(ca), cy + u * math.sin(ca) + w * math.cos(ca); m.novo(cadeira(x, y, a + r)); C.g(m, "jantar", x, y, rz=a + r, z=0.02, v=k, luz=0.09, alto=0.9); pu, pw = u * (1.0 if k < 2 else 0.52), w * (0.36 if k < 2 else 1.0); torno([(0.055, 0), (0.115, 0.016), (0.118, 0.018)], pu, pw, 0.752, lo, 28, g)
    [m.novo(vela(cx + d * math.cos(ca), cy + d * math.sin(ca), 0.16, 0.018, 0.775, True, energia=2.4, semente=k)) for k, d in enumerate((-0.22, 0.24))]; _limpa(N, m, (cx, cy, 1.5))


def _colo(N, m, q=0): k = int(q); x, y = [(0.20, 5.95), (1.15, 4.80), (2.35, 3.85)][k]; F(m, "inquilina", x, y, dz=2.22, v=k, luz=(0.60, 0.42, 0.26)[k], alto=-0.6); _limpa(N, m, (x, y, 0.5))


def _vigia_olhos(N, m, q=0): F(m, "doze_olhos", 1.52, 3.70, luz=0.34, alto=0.7); _limpa(N, m, (1.52, 3.70, 0.7))


def _na_arvore(N, m, q=0):
    for k, (x, y, z) in enumerate(((-2.92, 4.86, 2.93), (-2.28, 4.78, 3.06), (-1.62, 4.66, 3.12), (-0.98, 4.48, 3.24))): C.g(m, "empoleirado" if k % 2 else "jar_poleiro", x, y, (10, -14, 6, -8)[k], z=z, v=0 if k % 2 else k % 3, luz=0.15, alto=0.5, e=0.84)


ANOM = {"fre_lad_fechadura": _fechadura, "fre_lad_foge": _foge, "fre_lad_mureta": _mureta, "fre_carregam": _carregam, "fre_vizinhos": _vizinhos, "fre_caixao": _caixao, "fre_poleiro": _poleiro, "fre_lencois": _lencois, "fre_muro_costas": _muro_costas, "fre_iguais": _iguais,
        "fre_vidro": _vidro, "fre_chega": _chega, "fre_tabua": _tabua, "fre_poste_rosto": _poste_rosto, "fre_forro": _forro, "fre_pescador": _pescador, "fre_ceia": _ceia, "fre_colo": _colo, "fre_vigia_olhos": _vigia_olhos, "fre_na_arvore": _na_arvore}
NOITES, QUADROS = fichas("frente", ANOM)
