"""CAM 10 · Sótão: as vinte aparições da rodada 8 (só na noite 3). Peças comuns em r8.py; fichas em tools/dados/novas/sotao.txt."""
from comodo_sotao import *
from r8 import *
from comodo_sotao import mala as mala_sot      # a de mobilia tem o mesmo nome
C = Cena(CAM)
AX, AY = (ALC[0] + ALC[1]) / 2, (ALC[2] + ALC[3]) / 2                                   # o meio do alçapão


def _abre(N, m, k=1.0): m.mover(N["tampa"], (0, 0, 0), (-104 * k, 0, 0)); m.luz(N["l_alc"], 1.4 * k)


def _lad_sobe(N, m, q=0): _abre(N, m); C.g(m, "bandido", AX - 0.02, AY - 0.02, z=-1.42 + 1.02 * suave(q), v=int(q * 7) % 2, luz=0.10, alto=1.5)


def _lad_bau(N, m, q=0):
    x, y, r = anda([(1.95, 3.30), (2.45, 2.75), (3.05, 2.05)], q); b = N["bau"]["g"]; d = Vector((math.sin(rad(r)), -math.cos(rad(r)), 0)); m.mover(b, (x, y, 0.60 + 0.02 * math.sin(q * 14)), abs_=True); b.rotation_euler[2] = rad(r + 90)
    for s in (-1, 1): C.g(m, "ladrao_carrega", x + d.x * s * 0.66, y + d.y * s * 0.66, rz=r, e=0.96, luz=0.08, alto=1.3)


def _poltrona(N, m, q=0): p = N["poltrona"]; g = p["g"]; m.esconder(p["lencol"]); C.g(m, "ladrao_sofa", g.location.x + 0.02, g.location.y - 0.02, rz=-34, z=0.03, luz=0.10, alto=0.9)


def _piscas(N, m, q=0):
    """O ladrão enrolado no fio de luzes do Natal de 1979, que pisca sem estar ligado em nada."""
    x, y = 2.52, 2.62; C.g(m, "ladrao_sentado", x, y, z=0.11, luz=0.06, alto=0.6); r = rad(olha_camera(CAM, x, y)); c, s = math.cos(r), math.sin(r); cx, cy = x + s * 0.20, y - c * 0.20; pts = []; n = 150
    for k in range(n + 1): t = k / n; a = t * 6.283 * 5.2; ra = 0.305 + 0.02 * math.sin(k * 0.9); u, w = ra * math.cos(a), ra * 0.80 * math.sin(a); pts.append((cx + u * c - w * s, cy + u * s + w * c, 0.20 + 0.50 * t + 0.02 * math.sin(k * 0.5)))
    fim = pts[0]; pts = [(4.30, 2.28, 0.02), (3.70, 1.98, 0.012), (3.10, 2.10, 0.012), (fim[0] + 0.12, fim[1] - 0.10, 0.03)] + pts; m.novo(tubo(pts, 0.0036, liso("fio_piscas", (0.02, 0.035, 0.02), 0.6), None, "fio_piscas", res=2)); on, off = luz_mat("pisca_on", 26, (1.0, 0.86, 0.60)), liso("pisca_off", (0.20, 0.19, 0.17), 0.2, brilho=0.6)
    for k, p in enumerate(pts[1::4]): b = bola(0.0145, p[0], p[1], p[2] + 0.004, on if (k + int(q)) % 2 else off, sz=1.5, seg=10); grupo_luz(b, "out"); m.novo(b)


def _onze(N, m, q=0): M_ = N["malas"]; m.esconder(M_[10]["g"]); m.mover(M_[11]["g"], (0, 0, -0.203)); C.g(m, "onze", 2.42, 2.85, luz=0.14, alto=1.35, e=1.06)


def _corpos(N, m, q=0):
    m.esconder(*[k["g"] for k in N["malas"]], N["jornais"], N["bau"]["g"]); et = foto_mat("etiq_sot", IMG("etiquetas"), None, "UV", "FLAT", 0.95, 0.85, alfa="canal")
    for k, (y, z, n) in enumerate(((1.92, 0.004, 1), (2.48, 0.004, 5), (3.04, 0.004, 9), (2.20, 0.262, 7), (2.76, 0.262, 12), (3.62, 0.004, 3))):
        x = 1.36 + (0.06, -0.04, 0.05, 0.0, 0.07, -0.02)[k]; C.g(m, "corpo_lencol", x, y, rz=90 + (3, -4, 2, 5, -3, 4)[k], z=z, luz=0.035, alto=0.2, e=0.90)
        w, h = 0.20, 0.24; i, j = (n - 1) % 4, 2 - (n - 1) // 4; e = vazio(x + 0.80, y, z + 0.30, 62, "etiqueta_c"); malha("cartao_c", [(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [(0, 1, 2, 3)], et, False, e, [((i + a) / 4, (j + b) / 3) for a, b in ((0, 0), (1, 0), (1, 1), (0, 1))]); e.rotation_euler[0] = rad(-22); m.novo(e)


def _morta(N, m, q=0):
    x, y = 2.70, 2.30; C.g(m, "morta_moedas", x, y, rz=90, z=0.006, luz=0.34, alto=0.2)
    for k, (dx, dy) in enumerate(((-0.95, -0.42), (-0.95, 0.42), (0.0, -0.52), (0.0, 0.52), (0.95, -0.42), (0.95, 0.42))): m.novo(vela(x + dx, y + dy, (0.13, 0.09, 0.11, 0.15, 0.08, 0.12)[k], 0.019, 0.002, True, energia=5, semente=k))


def _na_mala(N, m, q=0): x, y = 2.55, 2.10; a = olha_camera(CAM, x, y) - 6; M_ = mala_sot(4, x, y, 0, a, 1.9, "01", 2); M_["tampa"].rotation_euler[0] = rad(-100); M_["g"].scale = (1.62,) * 3; m.novo(M_["g"]); c, s = math.cos(rad(a)), math.sin(rad(a)); C.g(m, "dobrado_pia", x + 0.20 * c + 0.12 * s, y + 0.20 * s - 0.12 * c, rz=a, z=0.10, v=min(4, round(q * 4)), luz=0.18, alto=0.4)


def _noiva(N, m, q=0): m.esconder(N["manequim"]["g"]); x, y = [(2.02, 4.36), (2.30, 3.42), (2.62, 2.40)][int(q)]; C.g(m, "noiva_fundo", x, y, luz=(0.20, 0.14, 0.10)[int(q)], alto=1.4)


def _berco(N, m, q=0): b = N["berco"]["g"]; C.g(m, "velha_agua", b.location.x, b.location.y, z=0.30, v=1, luz=0.20, alto=0.5, e=0.94)


def _alta(N, m, q=0):
    x, y = 2.45, 2.70; c = N["cadeirao"]["g"]; a = olha_camera(CAM, x, y); m.mover(c, (x, y, 0), abs_=True); c.rotation_euler[2] = rad(a); C.g(m, "crianca_vidro", x, y, z=0.36, luz=0.16, alto=0.7, e=0.92)


def _rosto_jan(N, m, q=0):
    m.esconder(N["noite"]); cx, cz, r = OCULO; f = plano(3.0, 3.0, cx, P + 1.3, cz, liso("breu_jan", (0.004, 0.004, 0.005), 1.0, brilho=0.0), 90, 0); f.visible_shadow = False; m.novo(f); C.g(m, "sala_rosto", cx, P + 0.42, rz=0, z=cz + 0.10, v=min(5, int(q)), luz=0.75, alto=0.0, e=4.7)


def _joelhos(N, m, q=0): g = C.g(m, "pelo_joelho", 2.40, 3.02, z=2.29, luz=0.06, alto=-1.0); g.rotation_euler[0] = rad(15 * q)


def _dobrada(N, m, q=0): g = C.g(m, "comprida_olha", 2.42, 3.62, luz=0.10, alto=1.7); dobra(g, 66, z0=1.70, larg=0.50, y0=0.0)


def _canto(N, m, q=0): g = C.g(m, "no_canto", 2.72, 4.55, rz=180, luz=0.18, alto=1.4); torce(g, 172 * suave(q))


def _olavo(N, m, q=0): C.g(m, "olavo_poco", AX - 0.02, 3.02, rz=olha_camera(CAM, AX, 3.02) + 6, z=0.028, luz=0.14, alto=0.7)


def _desce(N, m, q=0): k = int(q); x, y, z = [(2.62, 4.02, 2.58), (2.52, 3.05, 2.36), (2.60, 2.30, 2.12)][k]; C.g(m, "inquilina", x, y, z=z, v=k, luz=(0.18, 0.13, 0.08)[k], alto=-0.8)


def _maos_telha(N, m, q=0):
    R = random.Random(9); k = 0
    for x, y in ((1.85, 1.55), (1.62, 2.10), (1.50, 2.65), (1.40, 3.25), (1.75, 2.38), (2.02, 1.90), (3.52, 1.60), (3.75, 2.12), (3.95, 2.72), (4.05, 3.30), (3.62, 2.40), (3.42, 1.92), (2.10, 3.20), (3.40, 3.50)):
        t = trecho(q, 0.04 * k, 0.48 + 0.04 * k); k += 1; f = C.g(m, "mao", x, y, rz=olha_camera(CAM, x, y) + R.uniform(-40, 40), rx=90 + R.uniform(-10, 10), z=forro(x) + 0.30 - 0.34 * t, luz=0, e=1.5)
    l = area(2.7, 0.5, 1.2, 5, (0, 0.75, 0.65), 1.0, "out", (0.9, 0.93, 1.0)); m.novo(l)


def _costura(N, m, q=0):
    x, y = 2.42, 2.62; a = olha_camera(CAM, x, y) - 8; b = N["bau"]["g"]; c, s = math.cos(rad(a)), math.sin(rad(a)); m.mover(b, (x + 0.06 * -s, y + 0.06 * c, 0), abs_=True); b.rotation_euler[2] = rad(a); b.scale = (1, 1, 1); escurece(C.g(m, "costura", x, y, rz=a, z=-0.03, luz=0.05, alto=1.2), 0.55)


def _bolas(N, m, q=0):
    bpy.context.view_layer.update(); r = N["bolas"]["g"].rotation_euler[2]; v = [(0, 1, 2, 3, 4, 5, 0, 2, 4, 1, 3, 5), (0, 5, 2, 3, 0, 5, 4, 2, 4, 1, 0, 5)][int(q)]
    for k, b in enumerate(N["bolas"]["bolas"]): p = b.matrix_world.translation; C.g(m, "sala_rosto", p.x, p.y, (k * 37) % 30 - 15, z=p.z + 0.024, rx=-38, v=v[k], luz=0.0, e=0.52)
    m.esconder(*N["bolas"]["bolas"]); m.novo(area(3.5, 0.95, 1.2, 2.2, (0.35, 0.65, -1.0), 0.3, "out", (0.95, 0.96, 1.0)))


ANOM = {"sot_lad_sobe": _lad_sobe, "sot_lad_bau": _lad_bau, "sot_lad_poltrona": _poltrona, "sot_lad_piscas": _piscas, "sot_onze_mala": _onze, "sot_corpos_malas": _corpos, "sot_morta_velas": _morta, "sot_na_mala": _na_mala, "sot_noiva_anda": _noiva, "sot_velha_berco": _berco,
        "sot_cadeira_alta": _alta, "sot_rosto_janela": _rosto_jan, "sot_joelhos": _joelhos, "sot_dobrada": _dobrada, "sot_canto": _canto, "sot_olavo_tampa": _olavo, "sot_desce": _desce, "sot_maos_telha": _maos_telha, "sot_costura": _costura, "sot_bolas_rosto": _bolas}
NOITES, QUADROS = fichas("sotao", ANOM)
