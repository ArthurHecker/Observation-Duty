"""As vistas coloridas da guarita: o Monitor de perto (é nele que se joga, 4:3), a Mesa e a Janela, com a luz acesa e apagada, e o que aparece em recortes com transparência.
Também grava project/data/guarita.json com a posição de cada objeto que se toca.
    blender -b --factory-startup -P guarita_cor.py -- <monitor|mesa|janela|caida> [larg=2000] [am=48] [saida=pasta] [so=id,id] [base=1: aproveita o fundo já pronto em build/guarita, com o mesmo larg e am] [pedaco=x0,y0,x1,y1: só refaz esse retângulo do fundo, em pixels da imagem cheia]"""
import os, sys, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, render, tom
from bpy_extras.object_utils import world_to_camera_view
from exterior import *

A = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in A if "=" in a); V = [a for a in A if "=" not in a][0]; W = int(kv.get("larg", 2000)); H = round(W * (0.75 if V in ("monitor", "caida") else 0.45)); AM = int(kv.get("am", 48)); SAI = kv.get("saida", os.path.join(RAIZ, "build", "guarita")); os.makedirs(SAI, exist_ok=True); DADOS = os.path.join(RAIZ, "project", "data", "guarita.json")
GR = dict(poste="out", janela="out", guarita="lamp", van="out"); N = {}; cena_nova()


def cam(pos, alvo, lente):
    sc = bpy.context.scene; cd = bpy.data.cameras.new("c"); c = bpy.data.objects.new("c", cd); sc.collection.objects.link(c); sc.camera = c; c.location = pos; c.rotation_euler = (Vector(alvo) - Vector(pos)).to_track_quat("-Z", "Y").to_euler(); cd.lens = lente; cd.sensor_width = 36; cd.clip_start = 0.02; cd.clip_end = 200; return c


def uv(p):
    bpy.context.view_layer.update(); r = bpy.context.scene.render; r.resolution_x, r.resolution_y = W, H; q = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p)); return [round(q.x, 4), round(1 - q.y, 4)]


def meio(o, dz=0.0):
    bpy.context.view_layer.update(); m = [q for q in filhos(o) + [o] if q.type in ("MESH", "CURVE")]; c = [q.matrix_world @ Vector(b) for q in m for b in q.bound_box]; return Vector([(min(v[i] for v in c) + max(v[i] for v in c)) / 2 for i in range(3)]) + Vector((0, 0, dz))


AZUL = (0.62, 0.78, 1.15)                                                              # a noite puxa para o azul; só a lâmpada é quente
az = lambda k: tuple(k * x for x in AZUL)
LUZ = {"monitor": (13.0, dict(amb=0.55, lamp=1.0, out=az(0.10)), dict(amb=az(1.0), lamp=0.0, out=az(0.20))), "mesa": (13.0, dict(amb=0.5, lamp=1.0, out=az(0.10)), dict(amb=az(1.0), lamp=0.0, out=az(0.20))), "caida": (30.0, dict(amb=0.35, lamp=1.0, out=az(0.10)), dict(amb=az(1.0), lamp=0.0, out=az(0.20))), "janela": (5.0, dict(amb=az(0.10), lamp=1.0, out=(0.30, 0.27, 0.22)), dict(amb=az(0.16), lamp=0.0, out=(0.34, 0.31, 0.27)))}


def revela(d, pesos, e):
    L = sum(d[g] * np.array(p if isinstance(p, tuple) else (p, p, p), np.float32) for g, p in pesos.items()) * e; l = 1 - np.exp(-L); y = (l @ render.LUMA)[..., None]; l = y + (l - y) * 0.86                                                   # cor apagada
    l = np.where(l <= 0.0031308, l * 12.92, 1.055 * np.maximum(l, 1e-9) ** (1 / 2.4) - 0.055); return np.clip(0.5 + (l - 0.5) * 1.06, 0, 1)


def salva(a, nome):
    h, w = a.shape[:2]; im = bpy.data.images.new("s", w, h, alpha=True, float_buffer=False); im.colorspace_settings.name = "Non-Color"; im.alpha_mode = "CHANNEL_PACKED"; px = np.ones((h, w, 4), np.float32); px[..., : a.shape[2]] = a[::-1]; im.pixels.foreach_set(px.ravel()); im.filepath_raw = os.path.join(SAI, nome + ".png"); im.file_format = "PNG"; im.save(); bpy.data.images.remove(im)


ELA = {                                                                                  # ela, cada vez mais perto: (variante de ela_rua, x, y, claridade só dela vinda da janela)
    "ela1": (0, 7.30, 9.02, 0.0), "ela2": (1, 1.62, 8.74, 0.0), "ela3": (2, -2.05, 8.44, 0.24), "ela4": (0, -4.20, 8.41, 0.30), "ela5": (3, -5.12, 8.40, 0.30), "ela6": (4, -5.12, 8.40, 0.30)}
CAMADAS = {
    "bandido": lambda: [figura("bandido_vidro", GX1 - 0.05, 8.44, 0.0, 270, 0)],          # mais perto que o caixilho, para o rosto crescer: guarita.py recorta pelas folhas de vidro
    "macaneta": lambda: _gira(),
}


def _gira(): N["macaneta"].rotation_euler[0] = rad(38); return []                          # alguém aperta a alavanca pelo lado de fora: a ponta desce


def _macaneta_volta(): N["macaneta"].rotation_euler[0] = 0


terreno(N); jardim(N, 0.7); arvore(N); casa(N, GR); muro(N); rua(N, GR); van(N, GR); guarita(N, GR, True, 13.0); mundo_noite(0.06); sem_vidro(N)
N["l_teto"].data.energy *= 0.30 if V == "janela" else 0.16; N["l_mesa"].data.color = (1.0, 0.66, 0.34); N["l_tela"].data.energy *= 0.12; [setattr(N[k], "visible_glossy", V == "janela") for k in ("l_teto", "l_mesa")]      # quem manda na luz é a luminária
D = json.load(open(DADOS, encoding="utf-8")) if os.path.isfile(DADOS) else {}; [D.setdefault(v, {}) for v in ("monitor", "mesa", "janela", "caida")]; JA = D[V].get("camadas", {}) if "so" in kv else {}                    # refazendo só algumas: as outras ficam
def telas():
    """Onde cada tela aparece na vista: [x0, y0, x1, y1] de 0 a 1; a primeira é a grande."""
    bpy.context.view_layer.update(); g = N["monitor"].matrix_world; R_ = []
    for x, z, a, b, f in N["quadros_tela"]: q = [uv(g @ Vector((x + sx * a, f, z + sz * b))) for sx in (-1, 1) for sz in (-1, 1)]; R_.append([min(c[0] for c in q), min(c[1] for c in q), max(c[0] for c in q), max(c[1] for c in q)])
    return R_


if V != "janela":                                                                      # no jogo as câmeras ao vivo entram aqui, somadas ao brilho do vidro
    for o in [N["tela"], *N["minis"]]: o.data.materials[0] = liso("tela_apagada", (0.012, 0.014, 0.016), 0.12, brilho=0.6)
if V == "monitor":
    mz = GZ + 0.74; cam((GX0 + 0.43 + 0.85, 8.36, mz + 0.2332), (GX0, 8.36, mz + 0.2332), 36 * 0.85 / 0.962); t = telas(); g = N["monitor"].matrix_world; bpy.context.view_layer.update(); q = [uv(g @ Vector((sx * 0.2875, -0.004, z))) for sx in (-1, 1) for z in (0.0265, 0.0865)]
    D["monitor"] = {"tela": t[0], "minis": t[1:], "painel": [min(c[0] for c in q), min(c[1] for c in q), max(c[0] for c in q), max(c[1] for c in q)], "camadas": {}}; pf = [o for o in filhos(N["pasta"]) if o.name.startswith("img_foto")][0]
elif V == "mesa":
    cam((-5.93, 8.36, 1.52), (-7.6, 8.36, 1.285), 18.4); pf = [o for o in filhos(N["pasta"]) if o.name.startswith("img_foto")][0]
    D["mesa"] = {"pontos": {"radio": uv(meio(N["radio"])), "telefone": uv(meio(N["tel"])), "interfone": uv(meio(N["interfone"])), "manual": uv(meio(N["manual"])), "pasta": uv(meio(N["pasta"])), "quadro": uv(meio(N["quadro"])), "monitor": uv(meio(N["tela"]))}, "camadas": {}}
    t = telas(); D["mesa"]["tela"] = t[0]; D["mesa"]["minis"] = t[1:]
elif V == "caida":
    # a derrota: quem caiu está com o rosto na mesa, o olho a seis centímetros da madeira; a foto ficou de pé, encostada na caneca, com a luminária batendo de frente
    mz = GZ + 0.74; px, py = GX0 + 0.575, 8.775; torno([(0.036, 0), (0.040, 0.092), (0.037, 0.092), (0.033, 0.012)], px + 0.012, py + 0.066, mz, M("louca"), 30); tubo([(px + 0.050, py + 0.070, mz + 0.075), (px + 0.078, py + 0.074, mz + 0.055), (px + 0.050, py + 0.070, mz + 0.022)], 0.006, M("louca"))
    ft = vazio(px, py, mz + 0.001, 4, "foto_cai"); ft.rotation_euler[0] = rad(-13); FT = {n: foto_mat("cai_" + n, os.path.join(RAIZ, "project", "assets", "foto", n + ".webp"), None, "UV", "FLAT", 0.92, 0.42, alfa="canal") for n in ("frente", "dois")}
    pf = plano(0.150, 0.108, 0, -0.0001, 0.054, FT["frente"], 90, 0, ft, "img_cai"); [bpy.data.objects.remove(o, do_unlink=True) for o in list(bpy.data.objects) if o.type in ("MESH", "CURVE") and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith("caneta")]
    c = cam((GX0 + 0.560, 8.495, mz + 0.066), (px + 0.004, py, mz + 0.050), 39); c.data.dof.use_dof = True; c.data.dof.focus_distance = 0.281; c.data.dof.aperture_fstop = 6.3; c.data.clip_start = 0.01; bpy.context.view_layer.update()
    D["caida"] = {"camadas": {}, "foto": [uv(pf.matrix_world @ Vector((x, y, 0))) for x, y in ((-0.075, 0.054), (0.075, 0.054), (0.075, -0.054), (-0.075, -0.054))]}
else:
    cam((-6.98, 8.36, 1.50), (-5.5, 8.47, 1.44), 18.4); D["janela"] = {"pontos": {}, "camadas": {}, "porta": uv(meio(N["porta_gua"])), "macaneta": uv(meio(N["macaneta"]))}
E, CLARO, ESCURO = LUZ[V]; w, h = W // 4, H // 4


def rapida(): render.prepara(5, w, h); return revela(render.renderiza(cor=True), CLARO, E)


def le(nome):
    im = bpy.data.images.load(os.path.join(SAI, nome + ".png")); im.colorspace_settings.name = "Non-Color"; w, h = im.size; px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); bpy.data.images.remove(im); return px.reshape(h, w, 4)[::-1, :, :3].copy()


if "pedaco" in kv:                                                                     # mudou uma coisa só no fundo: o resto da imagem fica como está
    r = [int(x) for x in kv["pedaco"].split(",")]; render.prepara(AM, W, H); d0 = render.renderiza(r, True, AM, W, H, True); fz = np.minimum(*[np.minimum(np.arange(n) + 1, np.arange(n, 0, -1)).reshape(s) / 8.0 for n, s in ((r[2] - r[0], (1, -1)), (r[3] - r[1], (-1, 1)))]).clip(0, 1)[..., None]
    for n, p in ((V, CLARO), (V + "_escuro", ESCURO)): a = le(n); q = a[r[1]:r[3], r[0]:r[2]]; a[r[1]:r[3], r[0]:r[2]] = q * (1 - fz) + revela(d0, p, E) * fz; salva(a, n)
    print("COR pedaço", V, r, flush=True); render.fim(); sys.exit()
p0 = rapida()
if "base" in kv: f0 = le(V); assert f0.shape[:2] == (H, W), f0.shape
else: render.prepara(AM, W, H); d0 = render.renderiza(None, True, AM, W, H, True); f0 = revela(d0, CLARO, E); salva(f0, V); salva(revela(d0, ESCURO, E), V + "_escuro")
print("COR", V, flush=True)


def guarda():
    """Grava os lugares a cada camada pronta: se a máquina parar no meio, o que já foi feito vale."""
    json.dump({**D, V: {**D[V], "camadas": {**JA, **D[V]["camadas"]}}}, open(DADOS if "saida" not in kv else os.path.join(SAI, "guarita.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)


def camada(nome, faz, desfaz=None):
    """Acha onde a imagem muda numa versão pequena e só então renderiza o recorte em tamanho cheio."""
    novos = faz(); m = tom._caixa((np.abs(rapida() - p0).max(-1) > 0.045).astype(np.float32), 1) > 0.40; ys, xs = np.where(m)
    if len(ys):
        r = (max(0, xs.min() * 4 - 28), max(0, ys.min() * 4 - 28), min(W, xs.max() * 4 + 32), min(H, ys.max() * 4 + 32)); render.prepara(AM, W, H); f = revela(render.renderiza(r, True, AM, W, H, True), CLARO, E); b = f0[r[1]:r[3], r[0]:r[2]]; dif = np.abs(f - b).max(-1)
        q = tom._caixa((dif > 0.035).astype(np.float32), 2) > 0.30; q = tom._caixa(q.astype(np.float32), 5) > 0.04; al = tom._caixa(tom._caixa(q.astype(np.float32), 3), 3); salva(np.concatenate([f, al[..., None]], -1), f"{V}_{nome}"); D[V]["camadas"][nome] = [round(r[0] / W, 4), round(r[1] / H, 4), round(r[2] / W, 4), round(r[3] / H, 4)]
    for o in novos: [bpy.data.objects.remove(q, do_unlink=True) for q in filhos(o) + [o]]
    if desfaz: desfaz()
    print("COR camada", nome, D[V]["camadas"].get(nome), flush=True); guarda()


def camada_ela(nome, v, x, y, claro):
    """Ela na cena, com a sombra no chão. O alfa é a silhueta de verdade (o resto da cena vira máscara), e não a diferença: o cabelo preto no céu preto também conta."""
    sc = bpy.context.scene; r_ = sc.render; g = figura("ela_rua", x, y, 0.12, math.degrees(math.atan2(-6.98 - x, y - 8.36)), v); dela = {o.name for o in filhos(g)}; luz = None
    m = tom._caixa((np.abs(rapida() - p0).max(-1) > 0.03).astype(np.float32), 1) > 0.40      # antes de acender a luz que é só dela: uma luz a mais muda o grão da imagem inteira, e o recorte virava a tela toda
    if claro:
        col = bpy.data.collections.new("so_dela"); [col.objects.link(o) for o in filhos(g) if o.type in CORPO]; p = Vector((GX1 - 0.25, 8.15, 1.75)); a = Vector((x, y, 1.45)); luz = area(p.x, p.y, p.z, claro * (a - p).length ** 2 * 10, a - p, 0.5, "out", (1.0, 0.86, 0.66)); luz.light_linking.receiver_collection = col
    antes = {o.name: o.is_holdout for o in bpy.data.objects}; nos, film = sc.use_nodes, r_.film_transparent

    def silhueta(L, A, rect=None, am=24):
        render.prepara(am, L, A); sc.use_nodes = False; r_.film_transparent = True; r_.use_border = rect is not None; r_.use_crop_to_border = rect is not None
        if rect: e = 0.02; r_.border_min_x, r_.border_max_x, r_.border_min_y, r_.border_max_y = (rect[0] + e) / L, min(1.0, (rect[2] + e) / L), (A - rect[3] + e) / A, min(1.0, (A - rect[1] + e) / A)
        for o in bpy.data.objects:
            if o.name not in dela and hasattr(o, "is_holdout"): o.is_holdout = True
        q = os.path.join(SAI, "_sil.png"); r_.filepath = q; r_.image_settings.file_format = "PNG"; r_.image_settings.color_mode = "RGBA"; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(q); im.colorspace_settings.name = "Non-Color"; w_, h_ = im.size; px = np.empty(w_ * h_ * 4, np.float32); im.pixels.foreach_get(px); bpy.data.images.remove(im); os.remove(q)
        for o in bpy.data.objects: o.is_holdout = antes.get(o.name, False)
        r_.film_transparent = film; r_.image_settings.color_mode = "RGB"; return px.reshape(h_, w_, 4)[::-1, :, 3].copy()
    s = silhueta(w, h, None, 4); ys, xs = np.where(m | (s > 0.05)); r = (max(0, xs.min() * 4 - 28), max(0, ys.min() * 4 - 28), min(W, xs.max() * 4 + 32), min(H, ys.max() * 4 + 32)); sil = silhueta(W, H, r)
    render.prepara(AM, W, H); f = revela(render.renderiza(r, True, AM, W, H, True), CLARO, E); b = f0[r[1]:r[3], r[0]:r[2]]; dif = np.abs(f - b).max(-1); g_ = tom._caixa((dif > 0.03).astype(np.float32), 6) > 0.5; q = sil > 0.05
    for _ in range(400):                                                               # a sombra é o que mudou em volta dela, encostado nela: riscos soltos nas quinas são só o grão
        n = (tom._caixa(q.astype(np.float32), 2) > 0) & (g_ | q)
        if n.sum() == q.sum(): break
        q = n
    som = np.clip(tom._caixa(tom._caixa(q.astype(np.float32), 5), 5) * 1.15, 0, 1)
    salva(np.concatenate([f, sil[..., None]], -1), f"{V}_{nome}"); salva(np.repeat(som[..., None], 3, -1), f"{V}_{nome}_sombra"); D[V]["camadas"][nome] = [round(r[0] / W, 4), round(r[1] / H, 4), round(r[2] / W, 4), round(r[3] / H, 4)]
    for o in filhos(g) + [g] + ([luz] if luz else []): bpy.data.objects.remove(o, do_unlink=True)
    print("COR camada", nome, D[V]["camadas"][nome], flush=True); guarda()


D[V]["camadas"].update(JA); quer = kv["so"].split(",") if "so" in kv else None
if V == "caida": pf.data.materials[0] = FT["dois"]; camada("dois", lambda: [], None); pf.data.materials[0] = FT["frente"]
elif V == "janela":
    for k, f in CAMADAS.items():
        if quer is None or k in quer: camada(k, f, _macaneta_volta if k == "macaneta" else None)
    for k, q in ELA.items():
        if quer is None or k in quer: camada_ela(k, *q)
else:
    for n, arq in ((2, "foto_1979_noite2_sumindo.webp"), (3, "foto_1979_noite3_ela_saiu.webp")):
        a = os.path.join(REFS, "historia", arq)
        if (quer is None or f"foto{n}" in quer) and os.path.isfile(a): old = pf.data.materials[0]; pf.data.materials[0] = foto_mat(f"foto79_{n}", a, None, "UV", "FLAT", 0.9, 0.35); camada(f"foto{n}", lambda: [], None); pf.data.materials[0] = old
guarda(); render.fim(); print("COR FIM", flush=True)
