"""A família e os vigias de antes, em carne e osso: Rosa (a mãe), Olavo (o marido), Albertina em outras idades, o Doze, o menino, a filha e os Lavadores.
Cada um tem uma função que veste e dá rosto a um corpo já na pose (veste_rosa, veste_olavo, ...); as figuras prontas são só poses. Frente −Y, pés em z = 0."""
import copy
from gente import *
from gente import _malha_grupo, _braco_len, _camisola, _vestido_sentado, _alonga_ela, recorta
from gente2 import fita, roupa, bracos_baixos, tenis, _cats, HOMEM
import assombra as A_
import carne
import trajes as T_

ROSA = dict(age=62, male=0.0, muscle=0.15, weight=0.15, height=0.5)
OLAVO = dict(age=64, male=1.0, muscle=0.45, weight=0.45, height=0.55)


def _tecido(nome, cor, suja=0.35): return camisola_mat(nome, cor, suja)


def sapatos(H, v, pes=("L", "R")): co = liso("couro_p", (0.014, 0.011, 0.009), 0.32, brilho=0.6); tenis(H, v, co, liso("sola_p", (0.010, 0.009, 0.008), 0.6), pes)


def olho_no_fundo(H, v, jeito="morta", fundo=0.24): olhos(H, v, 0.0, jeito=jeito, fundo=fundo)


# ── Rosa: vestido escuro comprido, gola clara, coque ────────────────
def rosa_corpo(alt=1.62): return Corpo(ROSA, alt)


def _saia(d, H, sobe=0.03, sentada=False):
    """Do vestido fica só a saia: a blusa cobre o corte na cintura. Sentada, o corte vale só para o tronco: o colo e os joelhos continuam cobertos."""
    z = H.junta("spine05").z + sobe; q = H.junta("root"); zc = max(H.junta("lowerleg01.L").z, H.junta("lowerleg01.R").z) + 0.17
    recorta(d, (lambda p, n: p.z > z and (p.y > q.y - 0.12 or p.z > zc)) if sentada else (lambda p, n: p.z > z)); return d


def _cos(d, bl, folga=0.007, entra=0.045, desce=0.12):
    """De pé: a saia vai estreitando e entra por baixo da barra da blusa, como num cós. Cortada na altura da barra, ficava um vão preto entre as duas, porque o corpo coberto pela roupa não existe."""
    B = np.array([v.co[:] for v in bl.data.vertices], float); D = np.array([v.co[:] for v in d.data.vertices], float); bm = bmesh.new(); bm.from_mesh(bl.data); viz = {}
    for e in bm.edges:
        if e.is_boundary: i, j = e.verts[0].index, e.verts[1].index; viz.setdefault(i, []).append(j); viz.setdefault(j, []).append(i)
    bm.free(); visto = set(); barra = None
    for s in viz:
        pilha, lote = [s], []
        while pilha:
            i = pilha.pop()
            if i not in visto: visto.add(i); lote.append(i); pilha += viz[i]
        if lote and sum(np.linalg.norm(B[i] - B[j]) for i in lote for j in viz[i]) / 2 > 0.7 and (barra is None or B[lote][:, 2].min() < B[barra][:, 2].min()): barra = lote      # os punhos são voltas curtas
    z0 = float(B[barra][:, 2].min()); q = D[abs(D[:, 2] - z0) < 0.03]; c = (q[:, :2].min(0) + q[:, :2].max(0)) / 2; N_ = 90; hz, hr = np.full(N_, 9.0), np.zeros(N_)
    def bin_(p): return (np.arctan2(p[..., 1] - c[1], p[..., 0] - c[0]) / (2 * np.pi) * N_) % N_
    for i in barra:
        for j in viz[i]:
            for t in np.linspace(0, 1, 7):
                p = B[i] + (B[j] - B[i]) * t; k = int(bin_(p))
                if p[2] < hz[k]: hz[k], hr[k] = p[2], np.hypot(*(p[:2] - c))
    ok = np.where(hz < 8)[0]; todos = np.arange(N_); hz, hr = (np.interp(todos, np.concatenate([ok - N_, ok, ok + N_]), np.tile(a[ok], 3)) for a in (hz, hr)); hz, hr = (sum(np.roll(a, k) for k in (-2, -1, 0, 1, 2)) / 5 for a in (hz, hr))
    def le(a, p): b = bin_(p); i = np.floor(b).astype(int); f = b - i; return a[i % N_] * (1 - f) + a[(i + 1) % N_] * f
    u = D[:, 2] - le(hz, D); v = D[:, :2] - c; r = np.maximum(np.hypot(v[:, 0], v[:, 1]), 1e-6); alvo = np.minimum(r, le(hr, D) - folga - 0.20 * np.clip(u, 0, None)); t = np.clip((u + desce) / (desce - 0.008), 0, 1); t = t * t * (3 - 2 * t); D[:, :2] = c + v * ((r + (alvo - r) * t) / r)[:, None]
    fora = [f.index for f in d.data.polygons if np.mean(u[list(f.vertices)]) > entra]; d.data.vertices.foreach_set("co", D.astype(np.float32).ravel()); d.data.update(); fora = set(fora); bm = bmesh.new(); bm.from_mesh(d.data); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.index in fora], context="FACES"); bm.to_mesh(d.data); bm.free(); return d


def _calcos(H):
    """Um ovo em volta de cada pé, só para a queda do pano: a barra da saia escorrega por fora do sapato em vez de prender na sola."""
    r = []
    for l in ("L", "R"):
        a = H.junta("foot." + l); d = H.junta("toe3-1." + l) - a; d.z = 0; d.normalize(); q = a + d * 0.075
        o = bola(1.0, q.x, q.y, a.z - 0.030, liso("solo_tmp", (0.5, 0.5, 0.5), 1.0), 0.074, 0.180, 0.088, nome="calco_tmp", seg=20); o.rotation_euler = (0, 0, math.atan2(d.y, d.x) - math.pi / 2); r.append(o)
    return r


def veste_rosa(H, g, v, rosto, sentada=False, barra=0.09, pele="pele_defunto", cor=(0.62, 0.58, 0.55), boca=5, abre=0.7, olho="morta", quadros=26, vestido=(0.115, 0.105, 0.100), maos=None):
    """H já na pose do corpo; rosto(H) mexe só na cabeça, depois de a saia cair. maos(H) = onde as mãos pousam depois de a saia cair (antes, elas ficam altas: senão o pano as cobre). Blusa escura abotoada, gola de renda por baixo, saia até o chão."""
    pl = pele_mat(pele, cor, 0.6); c = corpo_malha(H, pl); mt = _tecido("vestido_rosa", vestido, 0.25); pe = _calcos(H)
    d = _vestido_sentado(H, c, barra, quadros, pe, mangas=0.5, folga=0.030, voxel=0.012, ponta=0.05) if sentada else _camisola(H, barra, 0.5, 0.95, quadros, c, fixos=pe, massa=0.26, pregas=0.03, franzido=0.012)
    for o in pe: bpy.data.objects.remove(o, do_unlink=True)
    if maos: maos(H)
    veste(_saia(d, H, sentada=True) if sentada else d, mt, 0.003, 1, v); roupa(H, "peito_r", ("torso", "neck"), mt, 0.002, 0.0, 0.02, v, lambda i: abs(H.V0[i][1]) < 0.030, 1, float(H.J[H.bones["neck01"]["head"]][2]) - 0.19); bl = T_.traje(H, "female_elegantsuit01", v, cima=vestido, pecas=("cima",), suja=0.3, solta=0.004, liso_=0.965)[0]; None if sentada else _cos(d, bl); roupa(H, "renda_r", ("torso", "neck"), _tecido("renda", (0.60, 0.57, 0.50), 0.3), 0.004, 0.0015, 0.02, v, lambda i: abs(H.V0[i][1]) < 0.078, 1, float(H.J[H.bones["neck01"]["head"]][2]) - 0.035); bpy.data.objects.remove(c, do_unlink=True); rosto(H)
    if boca: H.alongar("jaw", 1.0 + boca / 90); H.gira("jaw", (0, 1, 0), boca)
    arregala(H, abre); corpo_malha(H, pl, v, sem=T_.por_baixo("female_elegantsuit01")); olho_no_fundo(H, v, olho); carne.preso(H, cabelo_mat("cabelo_rosa", (0.085, 0.080, 0.075), 0.5), v, cheio=3.4, raio=0.046, alto=0.34, solto=120, mechas=3, fios=16); sapatos(H, v)
    q = H.junta("neck01"); br = bola(0.013, q.x, q.y - 0.088, q.z - 0.028, liso("camafeu", (0.62, 0.58, 0.50), 0.35, brilho=0.6), pai=v, sz=1.3, seg=16); br.scale.y *= 0.45


# ── Olavo: camisa clara, suspensório, bigode ───────────────────────
def olavo_corpo(alt=1.74): return Corpo(OLAVO, alt)


def veste_olavo(H, g, v, pele="pele_defunto", cor=(0.60, 0.55, 0.50), boca=0, abre=0.6, olho="morta", camisa=(0.56, 0.54, 0.48), terno=False, careca=0.30):
    """terno = a roupa em que foi enterrado; sem ele, camisa clara e suspensório, como no dia em que desceu ao porão."""
    pl = pele_mat(pele, cor, 0.55); peca = "male_elegantsuit01" if terno else "male_casualsuit01"
    if boca: H.alongar("jaw", 1.0 + boca / 90); H.gira("jaw", (0, 1, 0), boca)
    arregala(H, abre); corpo_malha(H, pl, v, sem=T_.por_baixo(peca)); olho_no_fundo(H, v, olho)
    if terno: T_.traje(H, peca, v, cor=0.35, suja=0.3, amassa=0.003)
    else:
        T_.traje(H, peca, v, cima=camisa, baixo=(0.060, 0.056, 0.052), suja=0.5); antes = A_.tom; A_.tom = lambda n: liso("couro_s", (0.030, 0.022, 0.016), 0.45, brilho=0.5) if n == "couro" else antes(n)
        try: A_.fitas(H, v, None, 0.026)
        finally: A_.tom = antes
    sapatos(H, v); cz = cabelo_mat("cabelo_olavo", (0.16, 0.155, 0.145), 0.5); carne.curto(H, cz, v, careca=careca); carne.bigode(H, cz, v)


# ── a foto de 1979: os dois sentados, um de cada lado dela ─────────
def _sentado(H, alt_, coxa=86, canela=84, abre=6, curva=4):
    senta(H, coxa, canela, abre); H.gira("spine05", (0, 1, 0), curva); H.gira("spine02", (0, 1, 0), curva); assento(H, alt_); return H.joint("root")


VIRA_R, VIRA_O = 44, -34                                                                # para onde os dois olham, em graus a partir da frente do corpo (esquerda deles +)


def rosa_foto(olha=None, boca=11):
    """Rosa sentada de três quartos, muito reta, as mãos no colo; só a cabeça vira para quem fotografa. Boca entreaberta. (O corpo gira 34° para a direita dela na cena da foto.)
    olha(H) = outra direção para o rosto: na câmera fantasma, ela vira para você."""
    g = vazio(nome="rosa_foto"); v = vazio(nome="v0", pai=g); H = rosa_corpo(1.64); H.alongar("neck01", 1.12); H.alongar("neck02", 1.12); r = _sentado(H, 0.45, abre=-4, curva=2)
    def maos(h, sobe=0.0):
        for l, s, x, z in (("L", 1, 0.29, 0.118), ("R", -1, 0.25, 0.146)): h.braco(l, np.array([r[0] + x, s * 0.035, r[2] + z + sobe]), (-0.5, s * 0.9, -0.35))
    maos(H, 0.075); [H.dedos(l, 0.45) for l in ("L", "R")]
    veste_rosa(H, g, v, lambda h: (h.gira("neck01", (0, 1, 0), 4), mira(h, olha(h) if olha else (math.cos(rad(VIRA_R)), math.sin(rad(VIRA_R)), -0.02), -9)), True, pele="pele_retrato", boca=boca, abre=1.0, olho="ela", maos=maos); return g


def olavo_foto(olha=None, boca=3):
    """Olavo sentado, os punhos nos joelhos, os ombros caídos, a cabeça para a frente, olhando por baixo das sobrancelhas."""
    g = vazio(nome="olavo_foto"); v = vazio(nome="v0", pai=g); H = olavo_corpo(1.76); r = _sentado(H, 0.46, abre=5, curva=5)
    for l, s in (("L", 1), ("R", -1)): q = H.joint("lowerleg01." + l); H.braco(l, np.array([r[0] + (q[0] - r[0]) * 0.60, q[1] * 1.02, q[2] + 0.140]), (-0.7, s * 0.7, -0.2)); H.dedos(l, 0.38)
    H.gira("neck01", (0, 1, 0), 8); mira(H, olha(H) if olha else (math.cos(rad(VIRA_O)), math.sin(rad(VIRA_O)), 0.0), 9); veste_olavo(H, g, v, pele="pele_retrato", boca=boca, abre=0.9, olho="ela", terno=True); return g
