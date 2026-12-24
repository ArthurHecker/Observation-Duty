"""As fotos presas na viga do porão: quem vigiou antes de você, sempre de costas, sentado, olhando. Saem cruas em build/fotos/vigia_<n>.png.
    blender -b --factory-startup -P fotos_vigias.py [-- larg=360 am=24]"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render
from comum import *
from comodo_vo import cadeira_balanco
import exterior as X

A = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []; kv = dict(a.split("=", 1) for a in A if "=" in a); W = int(kv.get("larg", 360)); H = W * 5 // 4; AM = int(kv.get("am", 24)); SAI = os.path.join(RAIZ, "build", "fotos"); os.makedirs(SAI, exist_ok=True)


def cam(pos, alvo, lente):
    sc = bpy.context.scene; cd = bpy.data.cameras.new("c"); c = bpy.data.objects.new("c", cd); sc.collection.objects.link(c); sc.camera = c; c.location = pos; c.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); cd.lens = lente; cd.sensor_width = 36; cd.sensor_fit = "VERTICAL"; cd.sensor_height = 36


def fundo(par, chao, z=3.2): caixa(8, 8, 0.1, 0, 0, -0.1, chao, 0); caixa(8, 0.1, z, 0, -2.25, 0, par, 0); caixa(0.1, 8, z, -2.6, 0, 0, par, 0)


def rosa():
    fundo(textura("p0", "decrepit_wallpaper", 1.6, (0.62, 0.58, 0.50), rel=0.4, sujeira=0.5), textura("c0", "old_wooden_floor_01", 1.8, (0.7, 0.6, 0.5))); c = cadeira_balanco(0, 0, 0, False); figura("costas", 0, -0.02, 0.10, 0, 0, c["piv"]); modelo("vintage_oil_lamp", 0.95, -1.55, 0.72, 0, alt=0.42); modelo("round_wooden_table_01", 0.95, -1.55, 0, 0, alt=0.72, tom=0.5)
    tapete(0, -0.9, 1.7, 1.1, textura("tp0", "velour_velvet", 1.0, (0.35, 0.22, 0.18))); ponto(0.95, -1.48, 1.02, 15, "lamp", 0.05); ponto(-1.4, 1.9, 2.3, 34, "lamp", 0.3); cam((1.42, 1.72, 1.78), (0.02, -0.28, 0.82), 44)


def albertina():
    fundo(textura("p1", "decrepit_wallpaper", 1.6, (0.80, 0.76, 0.66), rel=0.4, sujeira=0.3), textura("c1", "old_wooden_floor_01", 1.8, (0.7, 0.6, 0.5))); c = cadeira_balanco(0, 0, 0, True); figura("albertina", 0, -0.02, 0.10, 0, 0, c["piv"]); tapete(0, -0.95, 1.7, 1.1, textura("tp1", "velour_velvet", 1.0, (0.40, 0.24, 0.20)))
    plano(0.9, 1.3, -1.05, -2.18, 1.55, luz_mat("jan1", 0.8, (1, 1, 1)), 90); area(-1.05, -2.1, 1.55, 30, (0.2, 1, -0.2), 0.9, "out", (1, 1, 1)); ponto(1.6, 1.9, 2.3, 34, "lamp", 0.3); cam((1.36, 1.78, 1.74), (0.0, -0.28, 0.82), 44)


def olavo():
    fundo(textura("p2", "old_stone_wall", 1.9, (0.60, 0.57, 0.52), rel=1.5), textura("c2", "dirt_floor", 2.2, (0.55, 0.5, 0.45))); g = vazio(0, 0, 0, 0, "cad"); modelo("painted_wooden_chair_02", 0, 0, 0, 0, alt=0.92, pai=g, tom=0.42); figura("costas", 0, -0.04, 0.02, 0, 1); modelo("Lantern_01", 0.55, -0.95, 0, 0, alt=0.34)
    torno([(0.62, 0), (0.66, 0.30), (0.56, 0.32), (0.54, 0.02)], 0, -1.35, 0, textura("boca", "stone_wall_04", 0.8, (0.6, 0.58, 0.54), rel=1.2, mundo=False), 40); torno([(0.55, 0), (0.001, 0.0)], 0, -1.35, 0.10, M("breu"), 30); ponto(0.55, -0.80, 0.30, 7, "lamp", 0.05); ponto(1.2, 2.2, 2.0, 36, "lamp", 0.25); cam((0.42, 2.30, 1.74), (0, -0.25, 0.80), 44)


def jair():
    """Na mesma guarita, com o rosto virado só um pouco: dá para ver que ele percebeu a câmera."""
    N = {}; X.guarita(N, dict(guarita="lamp", poste="out", janela="out", van="out"), True, 24.0); X.cadeira(N, X.GX0 + 1.18, 8.36, 270, False); figura("costas", X.GX0 + 1.17, 8.36, X.GZ + 0.03, 270, 2); X.sem_vidro(N); cam((-4.75, 8.55, 1.95), (-7.0, 8.34, 1.12), 50)


def voce():
    """Você, agora: o mesmo enquadramento da CAM 0, só que mais perto."""
    N = {}; X.guarita(N, dict(guarita="lamp", poste="out", janela="out", van="out"), True, 40.0); X.cadeira(N, X.GX0 + 1.18, 8.36, 270); figura("vigia", X.GX0 + 1.17, 8.36, X.GZ + 0.03, 270, 0); X.sem_vidro(N); ponto(0.98, 8.05, 3.5, 160, "out", 0.11); cam((-0.95, 8.22, 3.0), (-6.45, 8.42, 1.00), 112)


for i, f in enumerate((rosa, albertina, olavo, jair, voce)):
    if kv.get("so") and str(i) not in kv["so"]: continue
    cena_nova(); f(); mundo(0.06, (1, 1, 1)); render.prepara(AM, W, H); d = render.renderiza(); L = sum(d[g] for g in ("amb", "lamp", "out")); e = 1.0 / max(1e-4, float(np.percentile(L, 88))); l = 1 - np.exp(-L * e * 0.9); l = np.where(l <= 0.0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - 0.055); render.salva_png(l, os.path.join(SAI, f"vigia_{i}.png")); print("FOTO", i, flush=True)
render.fim()
