"""O que a lente do interfone mostra quando quem chama é pequeno demais: só o alto da cabeça e os dedos na borda.
    blender -b --factory-startup -P interfone_davi.py [-- larg=640 am=40]   → build/rostos/davi.png"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render
from exterior import *
import gente2 as G2
from gente2 import Corpo, corpo_malha, pele_mat, olhos, roupa, cabelo_curto, junta_pes

def revela(d, pele=0.80, rua_=0.22):
    """A luz do interfone manda: a pele perto dela quase estoura, o cabelo fica escuro e a rua, no breu. pele e rua_ são os tons da testa e da calçada."""
    k = d["ir"]; h, w = k.shape; e = 1.0 / max(1e-6, float(np.percentile(k[int(h * 0.88):, int(w * 0.38):int(w * 0.62)], 60))); r = d["lamp"] + d["out"] + 0.25 * d["amb"]; er = 1.0 / max(1e-6, float(np.percentile(r[int(h * 0.55):], 90)))
    l = 1 - np.exp(-((k * e) ** 0.80 * -math.log(1 - pele ** 2.2) + r * er * -math.log(1 - rua_ ** 2.2))); return np.where(l <= 0.0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - 0.055)


A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; kv = dict(a.split("=", 1) for a in A if "=" in a); W = int(kv.get("larg", 640)); AM = int(kv.get("am", 40)); SAI = kv.get("saida", os.path.join(RAIZ, "build", "rostos", "davi.png"))
LENTE = (0.77, 7.24, float(kv.get("z", 1.45))); PUNHO = float(kv.get("punho", 1.12)); FRENTE = float(kv.get("frente", 0.19)); LADO = float(kv.get("lado", 0.062)); Y = float(kv.get("y", 7.55))


def pequeno(x, y, z):
    """Não é o menino: os dedos são compridos demais para a idade."""
    H = Corpo(dict(age=8, male=0.9, muscle=0.4, weight=0.45, height=0.5), 1.27); g = vazio(x, y, z, 0, "pequeno"); junta_pes(H, 0.14); r = H.joint("root"); H.dedos_longos(float(kv.get("longos", 1.25))); H.gira("head", (0, 1, 0), float(kv.get("baixa", 6)))
    for l, s in (("L", 1), ("R", -1)): H.braco(l, np.array([r[0] + FRENTE, s * LADO, PUNHO + 0.012 * s]), (-0.2, s * 0.7, -0.9)); H.dedos(l, float(kv.get("curva", 0.22)))
    H.assenta(); corpo_malha(H, pele_mat("pele_celia", (0.50, 0.39, 0.32), 0.05), g); olhos(H, g); roupa(H, "camiseta", ("torso", "hips", "uarm"), pano("camiseta_d", (0.52, 0.50, 0.44), 0.3, 100, 0.2), 0.034, 0.010, 0.07, g); cabelo_curto(H, (0.030, 0.020, 0.014), g, 0.013); return g


cena_nova(); N = {}; GR = dict(poste="lamp", janela="out", guarita="out", van="out"); terreno(N); muro(N); rua(N, GR); van(N, GR); mundo_noite(0.05)
for o in N.get("ocup", []): esconde(o)                                                 # a van, vista daqui, está vazia
pequeno(0.77, Y, 0.12); ponto(LENTE[0] + 0.03, LENTE[1] + 0.005, LENTE[2] + 0.11, 0.55, "ir", 0.015, (1, 1, 1))      # a luzinha do interfone fica num grupo só dela
sc = bpy.context.scene; cd = bpy.data.cameras.new("c"); c = bpy.data.objects.new("c", cd); sc.collection.objects.link(c); sc.camera = c; c.location = LENTE
alvo = Vector((LENTE[0], LENTE[1] + 1, LENTE[2] + math.tan(rad(float(kv.get("sobe", 5)))))); c.rotation_euler = (alvo - Vector(LENTE)).to_track_quat("-Z", "Y").to_euler(); cd.lens = float(kv.get("lente", 20)); cd.sensor_width = 36; cd.clip_start = 0.01
cd.dof.use_dof = True; cd.dof.focus_distance = 0.30; cd.dof.aperture_fstop = float(kv.get("f", 4.5))
render.prepara(AM, W, W); d = render.renderiza(); np.savez_compressed(SAI[:-4] + ".npz", **{k: d[k].astype(np.float32) for k in render.GRUPOS})
render.salva_png(revela(d), SAI); print("FOTO davi", flush=True); render.fim()
