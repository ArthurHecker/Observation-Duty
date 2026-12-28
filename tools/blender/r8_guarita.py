"""CAM 0 · Guarita: as vinte aparições da rodada 8. Peças comuns em r8.py; fichas em tools/dados/novas/guarita.txt."""
from comodo_guarita import *
from r8 import *
C = Cena(CAM)
DZ = GZ + 0.02                                                                         # o piso de dentro
CAR = 0.12                                                                             # a calçada


def _atras(N, m, q=0):
    k = int(q); x, y, r = [(-6.95, 9.12, 292), (-6.42, 9.05, 246), (-5.98, 8.80, 236)][k]; C.g(m, "ela_pe", x, y, rz=r, z=DZ, v=0, luz=(0.26, 0.22, 0.16)[k], alto=1.5, e=0.98)


def _teto(N, m, q=0): g = C.g(m, "pendente", -6.22, 9.02, z=2.50, luz=0.24, alto=-0.7); g.rotation_euler[0] = rad(7 * q)


def _embaixo(N, m, q=0): C.g(m, "escondido", -6.72, 9.06, z=DZ, v=0, luz=0.32, alto=0.8, e=1.05)


def _lad_porta(N, m, q=0): g = C.g(m, "bandido", -4.86, 7.70, rz=268, z=CAR, v=int(q), luz=0.34, alto=1.3); m.mover(N["macaneta"], giro=(0, -28 * q, 0)) if "macaneta" in N else None


def _lad_vidro(N, m, q=0): C.g(m, "bandido_vidro", -5.03, 9.02, rz=262, z=CAR, luz=0.30, alto=1.3)


def _lad_van(N, m, q=0): C.g(m, "ladrao_morto", -4.20, 9.52, rz=96, z=1.985, luz=0.40, alto=0.1)


def _guardas(N, m, q=0):
    m.esconder(N["vassoura_g"])
    for k, y in enumerate((7.99, 9.50)): C.g(m, "por_guardado", -5.10, y, z=CAR, v=k, luz=0.20, alto=1.5)


def _corpo_pe(N, m, q=0): C.g(m, "corpo_lencol", -5.36, 7.62, rz=90, rx=84, z=CAR + 0.95, luz=0.34, alto=0.4)


def _maos_vidro(N, m, q=0):
    R = random.Random(4)
    for k in range(8): t = trecho(q, 0.06 * k, 0.55 + 0.06 * k); C.g(m, "mao_porta", -5.585, 8.17 + 0.153 * k, rz=90 + R.uniform(-9, 9), rx=-90, z=0.62 + (0.42 + 0.10 * math.sin(k * 2.1)) * t, v=k % 4, luz=0, e=1.42)
    m.novo(foco(-4.2, 8.7, 2.1, 26, (-5.5, 8.7, 1.05), 50, "out", 0.2, (0.95, 0.96, 1.0)))


FILA = [("romeiros", 0), ("enlutada", 0), ("romeiros", 2), ("romeiros", 4), ("enlutada", 1), ("romeiros", 5), ("enlutada", 2), ("romeiros", 1), ("romeiros", 3)]


def _procissao(N, m, q=0):
    """Gente de luto com uma vela na mão, subindo a rua em direção à guarita."""
    k = int(q); p0, d = [((-17.6, 12.9), (-1.35, 0.46)), ((-11.4, 11.0), (-1.30, 0.42)), ((-6.45, 9.98), (-1.10, 0.30))][k]
    for i, (n, v) in enumerate(FILA):
        l = -0.42 if i % 2 else 0.42; f = i // 2 if k < 2 else i; x, y = p0[0] + d[0] * f + (0.0 if k < 2 else 0.0), p0[1] + d[1] * f + (l if k < 2 else (0.10 if i % 2 else 0.0)); z = CAR if y < 9.55 else 0.0; C.g(m, n, x, y, z=z, v=v, luz=(0.55, 0.30, 0.10)[k], alto=1.4); a = rad(olha_camera(CAM, x, y)); m.novo(vela(x + math.sin(a) * 0.36, y - math.cos(a) * 0.36, 0.20, 0.016, z + 1.02, True, energia=(1.8, 1.4, 0.8)[k], semente=i))


def _menino(N, m, q=0): C.g(m, "menino", -5.98, 9.05, z=DZ, luz=0.24, alto=1.0, e=1.06)


def _pescoco(N, m, q=0): m.esconder(N["vigia"]); k = int(q); g = C.g(m, "vigia", CAD[0], CAD[1], rz=270, z=DZ, luz=0.05, alto=1.4); cresce_pescoco(g, (0.16, 0.36, 0.60)[k], curva=0.0, altura=0.08, raio=0.075, sobe=0.05)


def _vazio(N, m, q=0): m.esconder(N["vigia"]); g = C.g(m, "vigia", CAD[0], CAD[1], rz=270, z=DZ, luz=0.10, alto=1.1); some(g, "corpo", "cabelo", "couro", "olhos", "pupila", "bola")


def _dois(N, m, q=0): C.g(m, "voce_porta", -6.12, 9.02, z=DZ, v=0, luz=0.24, alto=1.4)


def _testa(N, m, q=0): g = C.g(m, "ela_pe", -5.14 - 0.02 * q, 7.66, rz=270, z=CAR, luz=0.26, alto=1.4); tomba(g, 0, 26 * q)


def _pernas(N, m, q=0): g = C.g(m, "fr_moca", -5.16, 8.86, rz=90, z=2.80, luz=0.30, alto=-0.7, e=1.10); g.rotation_euler[0] = rad(7 * q)


def _atravessa(N, m, q=0):
    x, y, r = anda([(-3.85, 9.25), (-4.75, 7.95), (-5.60, 7.66), (-6.35, 7.95), (-6.30, 8.98)], suave(q)); C.g(m, "vulto", x, y, rz=r if q < 0.95 else olha_camera(CAM, x, y), z=CAR + 0.02, luz=0.30, alto=1.4, e=0.98)


def _caixao(N, m, q=0): m.esconder(N["chuva"]); g = caixao(-5.33, 7.64, CAR + 1.02, 90, True, None, (0.78, 0.10, -0.06, 0, 0, 8)); g.rotation_euler = (rad(84), 0, rad(90)); g.scale = (1.0, 0.99, 1.0); m.novo(g); C.g(m, "atras_porta", -5.20, 7.64, rz=90, z=CAR + 0.07, luz=0.24, alto=1.5, e=0.93)


def _tabuas(N, m, q=0):
    k = int(q); m.esconder(N["leite"]); t = textura("tabua_gua", "worn_planks", 0.9, (1.15, 0.98, 0.80), rel=1.2, sujeira=0.3, mundo=False, giro=90); pr = M("ferro")
    for i, (z, a, y) in enumerate(((1.02, 4, 8.70), (1.52, -5, 8.68), (1.27, 9, 8.72), (1.76, 3, 8.71), (0.86, -7, 8.69))[:(1, 3, 5)[k]]):
        b = caixa(0.030, 1.52, 0.135, -5.395 + 0.006 * i, y, z, t, 0.004, rx=a); m.novo(b); [m.novo(bola(0.010, -5.375 + 0.006 * i, y + s * 0.68, z + 0.067 + s * 0.68 * math.tan(rad(a)), pr, seg=8)) for s in (-1, 1)]
    C.g(m, "olavo_martelo", -4.96, (9.36, 8.16, 8.76)[k], rz=(262, 280, 268)[k], z=CAR, luz=0.30, alto=1.4)


def _van_rosto(N, m, q=0):
    bpy.context.view_layer.update(); vd = [o for o in filhos(N["van"]) if o.type == "MESH" and abs(o.matrix_world.translation.x + 4.43) < 0.10 and abs(o.matrix_world.translation.y - 9.665) < 0.05 and o.matrix_world.translation.z > 1.0]; m.esconder(*vd, *N["ocup"]); m.novo(caixa(1.10, 0.02, 0.75, -4.43, 10.22, 1.05, liso("breu_van", (0.006, 0.006, 0.007), 1.0, brilho=0.0), 0))
    C.g(m, "sala_rosto", -4.42, 9.86, z=1.46, v=min(5, int(q)), luz=0.55, alto=0.0, e=2.75)


# ── quem toca o interfone (rodada 8) ───────────────────────────────
def _visita(nome, forca=0.5, **k):
    """Alguém na frente da porta, virado para a câmera do poste."""
    def f(N, m, q=0): C.g(m, nome, *PORTA, luz=forca, z=GZ + k.get("z", 0.0), v=k.get("v", 0), giro=k.get("giro", 0.0), alto=k.get("alto", 1.5), e=k.get("e", 1.0))
    return f


def _vis_voce(N, m, q=0):
    """O corpo do 13, de pé na porta, de costas para a câmera do poste, sem ninguém que o segure. A cabeça caiu para trás: o rosto dele olha para a lente, de ponta-cabeça."""
    C.g(m, "voce_morto", *PORTA, luz=0.55, z=GZ + 0.03, v=1, giro=168, alto=1.45)


def _vis_olavo(N, m, q=0): g = C.g(m, "olavo_martelo", *PORTA, z=GZ + 0.33, luz=0.40, alto=1.5); tomba(g, 34); dobra(g, 9, 1.0)


def _vis_cantores(N, m, q=0):
    """Três crianças de vestido branco, de frente para a câmera. Só que na frente também é cabelo."""
    for k, (dx, dy, e) in enumerate(((0.10, -0.52, 0.94), (0.0, 0.02, 1.06), (0.16, 0.50, 0.84))): x, y = PORTA[0] + dx, PORTA[1] + dy; C.g(m, "fr_crianca", x, y, giro=(8, 0, -9)[k], z=GZ, v=k, luz=0.26, alto=1.0, e=e)


def coroa(x, y, z, rz, r=0.36, n=78, faixa="13"):
    """Coroa de flores de velório, em pé no ar: flores claras em volta de um aro de folhas, a fita larga com o número."""
    g = vazio(x, y, z, rz, "coroa"); R = random.Random(5); fo = liso("folha_cor", (0.035, 0.070, 0.030), 0.6); fl = [liso("flor_cor%d" % k, c, 0.75) for k, c in enumerate(((0.78, 0.76, 0.70), (0.66, 0.62, 0.55), (0.42, 0.16, 0.17)))]
    tubo([(r * math.cos(k * math.pi / 20), 0, r * math.sin(k * math.pi / 20)) for k in range(40)], 0.075, fo, g, "aro", ciclico=True, res=4)
    for k in range(190): a, b = R.uniform(0, 6.283), R.uniform(-1.9, 1.9); rr = r + 0.105 * math.sin(b); o = bola(0.030, rr * math.cos(a), -0.085 * math.cos(b), rr * math.sin(a), fo, 0.35, 1.0, 1.6, g, "folha_c", 8); o.rotation_euler = (R.uniform(-0.6, 0.6), -a + R.uniform(-0.9, 0.9), R.uniform(-0.6, 0.6))
    for k in range(n):
        a = 6.283 * k / n + R.uniform(-0.05, 0.05); b = (-1.0, 0.0, 1.0)[k % 3] * 0.80 + R.uniform(-0.15, 0.15); rr = r + 0.085 * math.sin(b); c = Vector((rr * math.cos(a), -0.092 * math.cos(b), rr * math.sin(a))); mt = fl[2 if k % 9 == 4 else R.randrange(2)]; d = Vector((0.55 * math.sin(b) * math.cos(a), -1.0, 0.55 * math.sin(b) * math.sin(a))).normalized(); u = d.cross(Vector((0.3, 0.1, 1))).normalized(); w = d.cross(u)
        for j, (rp, alt, t) in enumerate(((0.030, 0.0, 9), (0.020, 0.008, 7), (0.009, 0.015, 4))):
            for i in range(t): f = 6.283 * i / t + j * 0.4; p = c + (u * math.cos(f) + w * math.sin(f)) * rp + d * alt; bola(0.0135, *p, mt, 1.0, 1.0, 1.0, g, "petala_c", 7)
    fi = liso("fita_cor", (0.70, 0.68, 0.66), 0.45, brilho=0.5); caixa(0.66, 0.006, 0.105, 0, -0.112, -0.055, fi, 0.002, pai=g).rotation_euler = (0, rad(-24), 0)
    for s in (-1, 1): grade("ponta", 12, 30, lambda a, b, s=s: (s * 0.07 + (a - 0.5) * 0.10 + s * 0.05 * b + 0.012 * math.sin(b * 7 + s), -0.105 + 0.016 * math.sin(b * 9 + a * 2), -0.36 - 0.52 * b + 0.02 * a * s), fi, g, 0.002)
    t = bpy.data.curves.new("num_c", "FONT"); t.body = faixa; t.size = 0.105; t.extrude = 0.0008; t.align_x = "CENTER"; t.align_y = "CENTER"; t.materials.append(liso("tinta_cor", (0.02, 0.018, 0.018), 0.7)); o = bpy.data.objects.new("num_c", t); bpy.context.scene.collection.objects.link(o); o.parent = g; o.location = (0, -0.1175, 0); o.rotation_euler = (rad(90), rad(-24), 0); return g


def _vis_flores(N, m, q=0): x, y = PORTA; g = coroa(x, y, GZ + 1.28, olha_camera(CAM, x, y)); m.novo(g); clareia(m, g, CAM, 0.40, 1.0, alvo=(x, y, GZ + 1.2))


ANOM = {"gua_atras": _atras, "gua_teto": _teto, "gua_embaixo": _embaixo, "gua_lad_porta": _lad_porta, "gua_lad_vidro": _lad_vidro, "gua_lad_van": _lad_van, "gua_guardas": _guardas, "gua_corpo_pe": _corpo_pe, "gua_maos_vidro": _maos_vidro, "gua_procissao": _procissao,
        "gua_menino": _menino, "gua_pescoco": _pescoco, "gua_vazio": _vazio, "gua_dois": _dois, "gua_testa": _testa, "gua_pernas": _pernas, "gua_atravessa": _atravessa, "gua_caixao": _caixao, "gua_tabuas": _tabuas, "gua_van_rosto": _van_rosto}
NOITES, QUADROS = fichas("guarita", ANOM)
VIS = {"coveiro": _visita("vis_coveiro", 0.45), "medico": _visita("vis_medico", 0.45), "eletricista": _visita("vis_eletricista", 0.45), "padre": _visita("vis_padre", 0.55), "motorista": _visita("vis_motorista", 0.50), "carteiro": _visita("vis_carteiro", 0.42),
       "jair": _visita("vis_jair", 0.45), "voce": _vis_voce, "olavo": _vis_olavo, "cantores": _vis_cantores, "censo": _visita("sem_rosto", 0.45, alto=1.7), "flores": _vis_flores, "trouxa": _visita("rosa_embala", 0.40), "auditor": _visita("por_guardado", 0.42, v=0, alto=1.6)}
ANOM.update({"gua_visita_" + k: f for k, f in VIS.items()}); NOITES.update({"gua_visita_" + k: [1, 2, 3] for k in VIS})
