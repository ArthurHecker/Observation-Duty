"""O recorte de quem está na cena: que pontos da imagem são a pessoa (e não a sombra dela, nem o que ela mexeu), e onde ficam a cabeça, o pescoço, os olhos e os pés.
Com isto o jogo faz quem é encarado entortar o pescoço, se inclinar e chegar perto da lente, sem assar nada de novo (project/scripts/view/chega.gd).
    blender -b --factory-startup -P recorte.py -- <comodo> [so=id,id] [noites=1,2,3] [refaz=1]      os recortes que faltam das cenas já assadas
Saída, ao lado de cada imagem: build/placas/<comodo>/<id>_n<n>_<i>.gente.png e <id>_n<n>.gente.json (uma ficha por quadro).
Onde são vários, saem também <id>_n<n>_<i>.todos.png, com todos eles (só um vira o rosto e vem, mas na térmica todos estão gelados), e .todos.npy, a distância de cada
ponto deles até a câmera, de 4 em 4 pontos: quem anda pelo cômodo passa atrás de uns e na frente de outros. todos=1: só estes, onde faltam."""
import json, os, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy
from mathutils import Vector
import base
from base import filhos, CORPO, pontos
W, H = 1280, 720


FIOS = ("CURVE", "FONT")                                       # cordas, costuras, cordões, números bordados: tubos e letras, que não são malha mas vão com a pessoa


def a_vista(): return {o for o in bpy.context.scene.objects if o.type in CORPO + FIOS and not o.hide_render}


def _onde(o):
    """A folha com o número ou o nome da roupa não está pendurada na pessoa: vale a marca por onde ela foi projetada no pano (gente5b.estampa)."""
    return bpy.data.objects.get(o.get("de", ""), o)


def _malha(o): return o.type == "MESH" and "de" not in o


def _raiz(o):
    o = _onde(o)
    while o is not None:
        if o.get("gente"): return o
        o = o.parent
    return None


INTEIRO = {"sala_lencois": "coberta", "sala_boi": "boi"}      # quem está debaixo de um pano vem com ele, inteiro: tudo o que está pendurado neste nó
TUDO = {"davi_marionete", "davi_roupas_pes", "sot_presente", "sot_poltrona", "sala_danca"}      # a coisa é tudo o que apareceu: o boneco e a mão que o segura, as roupas e os pés, o embrulho, o lençol da poltrona, o casal que dança
MEXIDO = {"jar_esp_perto": ("espantalho",), "jar_esp_treze": ("espantalho",), "jar_mesa": ("espantalho", "mesa_posta", "cruz_vazia")}      # já estava no cômodo e saiu do lugar. Não reage ao olhar: o recorte serve para os Lavadores passarem por trás
JUNTO = {"sala_ladrao_sofa": "pano_cai", "jar_rosa_tanque": "lenco_rosa", "sot_corpos_malas": "cartao_c", "davi_coelho_grande": "bola", "davi_coelhos": "bola", "coz_mulher_fogao": "coque", "jar_rede": "vara_rede", "coz_amarrados": "cabelo_amarra",
         "frente_varre": "vassoura7", "sot_lad_piscas": "fio_piscas bola", "cor_vela_anda": "vela", "gua_procissao": "vela",
         "jar_voce": "painted_wooden_chair_02", "gua_velha": "plastic_monobloc_chair_01"}      # peça solta que está em cima da pessoa, ou na mão dela, e vai com ela (a vela: só a dela, e não a do vizinho)


def _acha(o, nome):
    o = _onde(o)
    while o is not None and o.name.split(".")[0] != nome: o = o.parent
    return o


def _no(o, nome): return _acha(o, nome) is not None


def junto(aid, o, f):
    """Esta peça solta vai com a pessoa da ficha f?"""
    for nome in JUNTO.get(aid, "").split():
        g = _acha(o, nome)
        if g is not None and (nome != "vela" or np.hypot(g.matrix_world.translation.x - f["pe"][0], g.matrix_world.translation.y - f["pe"][1]) < 0.5): return True
    return False


def quem(antes):
    """As peças da pessoa que entrou: as figuras do elenco; sem figura, tudo o que é novo, menos o que é marca em parede ou papel (não faz sombra)."""
    novos = a_vista() - antes; g = [o for o in novos if _raiz(o) is not None]
    return g or ([o for o in novos if o.visible_shadow] if any(o.type in CORPO for o in novos) else [])      # só fios (a cabeleira que desce do teto): não é uma pessoa


def alvo(aid, antes):
    if aid in MEXIDO: return [o for o in a_vista() if any(_no(o, n) for n in MEXIDO[aid])]
    if aid in INTEIRO: return [o for o in a_vista() - antes if _no(o, INTEIRO[aid])]
    return list(a_vista() - antes) if aid in TUDO else quem(antes)


def na_tela(p):
    from bpy_extras.object_utils import world_to_camera_view
    v = world_to_camera_view(bpy.context.scene, bpy.context.scene.camera, Vector(p)); return v.x, 1.0 - v.y, v.z


def _mundo(o, n=0):
    P = pontos(o); P = P if not n or len(P) <= n else P[:: max(1, len(P) // n)]; M = np.array(o.matrix_world); return P @ M[:3, :3].T + M[:3, 3]


def _tampado(P, meus, quem_tampa=None):
    """De P (pontos no mundo), a parte que se vê da câmera: um móvel na frente tampa, vidro não. quem_tampa = conjunto que recebe os móveis achados."""
    sc = bpy.context.scene; dep = bpy.context.evaluated_depsgraph_get(); o_ = sc.camera.matrix_world.translation; n = v = 0
    for p in P:
        x, y, z = na_tela(p)
        if z <= 0: continue
        n += 1
        if not (0 <= x <= 1 and 0 <= y <= 1): continue
        d = Vector(p) - o_; L = d.length; d.normalize(); de = o_; livre = True
        for _ in range(4):
            ok, onde, _, _, ob, _ = sc.ray_cast(dep, de, d, distance=max(0.0, L - (de - o_).length - 0.03))
            if not ok or ob.original in meus: break
            if ob.hide_render or ob.name.startswith("vidro"): de = onde + d * 0.004; continue
            livre = False
            if quem_tampa is None: break
            quem_tampa.add(ob.original); de = onde + d * 0.004                         # atrás deste pode haver outro
        v += livre
    return v / max(1, n)


def _dentro_de(o, topo):
    o = _onde(o)
    while o is not None:
        if o == topo: return True
        o = o.parent
    return False


def _dono(pai, cabs):
    """O nó de uma pessoa só: sobe a partir da cabeça até onde começaria outra pessoa."""
    n = pai
    while n.parent is not None and sum(_dentro_de(k, n.parent) for k in cabs) <= 1: n = n.parent
    return n


def ficha(objs, inteiro=False):
    """Quem reage: a pessoa que mais aparece. Devolve a ficha dela (cabeça, pescoço, olhos e pés, na imagem de 0 a 1 e no cômodo em metros) e as peças dela.
    Quando são várias, as outras ficam onde estão: é uma só que vira o rosto e vem."""
    bpy.context.view_layer.update(); meus = set(objs); cabs, bot = {}, {}; cam = np.array(bpy.context.scene.camera.matrix_world.translation); corpos = [o for o in objs if _malha(o)]
    for o in objs:
        if o.type == "MESH" and o.name.startswith("olhos"): cabs.setdefault(o.parent, []).append(_mundo(o).mean(0))
        elif _malha(o) and o.parent is not None and o.parent.name.split(".")[0] == "botao" and _no(o, "olhos"): bot.setdefault(o.parent, []).append(_mundo(o).mean(0))
    for b, v in bot.items(): cabs.setdefault(b.parent.parent, []).append(np.mean(v, 0))      # os olhos do espantalho são botões costurados
    for ra in {_raiz(o) for o in corpos} - {None}:                                      # rosto coberto (saco, capuz, véu): a cabeça é o alto da figura
        if any(_dentro_de(k, ra) for k in cabs): continue
        S = np.concatenate([_mundo(o, 4000) for o in corpos if _raiz(o) == ra]); al = float(np.quantile(S[:, 2], 0.998)); K = S[S[:, 2] > al - 0.22]; K = K[np.linalg.norm(K[:, :2] - np.median(K[:, :2], 0), axis=1) < 0.2]
        if len(K) and al - S[:, 2].min() > 0.6: cabs[ra] = [K.mean(0)]
    if inteiro: cabs = {}
    foco = bpy.context.scene.camera.data.lens / bpy.context.scene.camera.data.sensor_width; melhor = None
    for pai, e in cabs.items():
        dono = _dono(pai, cabs); dela = [o for o in objs if _dentro_de(o, dono)]; pecas = [o for o in dela if _malha(o)]
        if not pecas: continue
        T = np.concatenate([_mundo(o, 1500) for o in pecas]); sem = len(e) < 2; c = np.mean(e, 0); mesmos = [o for o in pecas if o.name.startswith("corpo")]; Q = np.concatenate([_mundo(o) for o in mesmos]) if mesmos else T
        d = np.linalg.norm(Q - c, axis=1); cab = Q[d < 0.15].mean(0) if (d < 0.15).sum() > 30 else c; d = np.linalg.norm(Q - cab, axis=1); peito = Q[(d > 0.24) & (d < 0.52)]; x, y, z = na_tela(cab)
        if not (-0.1 < x < 1.1 and -0.1 < y < 1.1) or z < 0.05: continue
        eixo = (peito.mean(0) - cab) if len(peito) > 30 else np.array([0, 0, -1.0]); eixo = eixo / max(np.linalg.norm(eixo), 1e-6); rai = foco * 0.125 / max(z, 0.1); olhos = []
        for q in ([] if sem else e): u, v, _ = na_tela(q); vis = _tampado([q + (cam - q) * 0.02], meus) > 0; olhos.append([round(u, 4), round(v, 4), round(float(np.dot((q - cab) / max(np.linalg.norm(q - cab), 1e-6), (cam - cab) / np.linalg.norm(cam - cab))) if vis else -1.0, 2)])
        ra = _raiz(pecas[0]); lado = np.array(ra.matrix_world)[:3, :3] @ np.array([0, -1.0, 0]) if ra is not None else None; ida = cam - cab
        frente = float(np.mean([o[2] for o in olhos])) if olhos else (0.0 if lado is None else float(np.dot(lado, ida) / max(np.linalg.norm(lado) * np.linalg.norm(ida), 1e-6)))      # virada para a câmera?
        busto = Q[np.linalg.norm(Q - cab, axis=1) < 0.60]; alto = _tampado(busto[np.random.default_rng(5).permutation(len(busto))[:160]], set(dela)); nota = rai * (0.2 + _tampado(Q[np.linalg.norm(Q - cab, axis=1) < 0.16][::40], set(dela))) * (0.5 + 0.5 * alto) * (0.75 + 0.5 * max(0.0, frente))
        if melhor is None or nota > melhor[0]: melhor = (nota, dict(cab=[round(x, 4), round(y, 4), round(rai, 4)], pesc=[round(v, 4) for v in na_tela(cab + eixo * 0.145)[:2]], olhos=olhos[:2], c3=[round(float(v), 3) for v in cab], alto=round(alto, 2), frente=round(frente, 2)), dela, T)
    dela, T = melhor[2:] if melhor else (objs, np.concatenate([_mundo(o, 1500) for o in corpos] or [np.zeros((1, 3))])); z0, z1 = np.quantile(T[:, 2], [0.002, 0.998]); baixo = T[T[:, 2] < z0 + 0.10]
    f = dict(pe=[round(float(baixo[:, 0].mean()), 3), round(float(baixo[:, 1].mean()), 3), round(float(z0), 3)], topo=round(float(z1), 3), meio=[round(float(v), 3) for v in T.mean(0)], gente=len(cabs), **(melhor[1] if melhor else {}))
    f["livre"] = round(_tampado(T[np.random.default_rng(3).choice(len(T), min(260, len(T)), replace=False)], set(dela)), 2); return f, dela


def mascara(objs, rect, arq, amostras=12):
    """O recorte em cinza: branco onde é a pessoa e nada passa na frente dela. Só entram no render ela e os móveis que a tampam (medidos com raios): sai em poucos segundos."""
    sc = bpy.context.scene; r = sc.render; c = sc.cycles; dentro = set(objs); volta = []; na_frente = set(); bpy.context.view_layer.update()
    T = np.concatenate([_mundo(o, 900) for o in objs if o.type in CORPO]); _tampado(T[np.random.default_rng(1).permutation(len(T))[:2600]], dentro, na_frente)

    def poe(o, k, v): volta.append((o, k, getattr(o, k))); setattr(o, k, v)
    for o in sc.objects:
        if o.type == "LIGHT" and not o.hide_render: poe(o, "hide_render", True)
        elif o.type not in ("LIGHT", "EMPTY", "CAMERA") and o not in dentro and not o.hide_render: poe(o, *(("is_holdout", True) if o in na_frente else ("hide_render", True)))
    r.engine = "CYCLES"; poe(sc.cycles_curves, "shape", "RIBBONS")
    for k, v in (("samples", amostras), ("max_bounces", 0), ("diffuse_bounces", 0), ("glossy_bounces", 0), ("transmission_bounces", 0), ("transparent_max_bounces", 8), ("use_adaptive_sampling", False), ("use_denoising", False)): poe(c, k, v)
    e = 0.02
    for k, v in (("film_transparent", True), ("use_persistent_data", False), ("use_compositing", False), ("resolution_x", W), ("resolution_y", H), ("resolution_percentage", 100), ("use_border", True), ("use_crop_to_border", True), ("border_min_x", (rect[0] + e) / W), ("border_max_x", min(1.0, (rect[2] + e) / W)), ("border_min_y", (H - rect[3] + e) / H), ("border_max_y", min(1.0, (H - rect[1] + e) / H)), ("filepath", arq), ("threads_mode", "FIXED"), ("threads", 2)): poe(r, k, v)
    poe(r.image_settings, "file_format", "PNG"); poe(r.image_settings, "color_mode", "RGBA"); poe(r.image_settings, "color_depth", "8"); bpy.ops.render.render(write_still=True)
    for o, k, v in reversed(volta): setattr(o, k, v)
    a = _abre(arq)[:, :, 3]; os.remove(arq); return a


def _abre(arq):
    im = bpy.data.images.load(arq); im.colorspace_settings.name = "Non-Color"; w, h = im.size; a = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(a); bpy.data.images.remove(im); return a.reshape(h, w, 4)[::-1]


def grava(a, arq):
    """PNG cinza de 8 bits, pelo próprio Blender."""
    h, w = a.shape; im = bpy.data.images.new("rec", w, h, float_buffer=False); im.colorspace_settings.name = "Non-Color"; px = np.ones((h, w, 4), np.float32); px[..., :3] = np.clip(a, 0, 1)[::-1, :, None]; im.pixels.foreach_set(px.ravel()); r = bpy.context.scene.render.image_settings; g = (r.file_format, r.color_mode, r.color_depth)
    im.filepath_raw = arq; im.file_format = "PNG"; im.save(); bpy.data.images.remove(im); r.file_format, r.color_mode, r.color_depth = g


def quais(tipo, qs):
    """De que quadros o jogo precisa: numa cena que acontece uma vez, só do último (quando ela percebe você, já acabou); no resto, de todos."""
    return [len(qs) - 1] if tipo == "sequencia" or len(qs) > 8 else list(range(len(qs)))


SEM_OLHO = {"sala_chuva"}                                      # o guarda-chuva é dela e cobre o rosto: dois olhos acesos no pano não fazem sentido
SO_UM = {"cor_atras_dele"}                                    # um está vivo e o outro não: a térmica só pode esfriar o segundo


def distancia(objs, a, rect, P=4):
    """Metros da câmera até quem está na cena, um raio para cada P × P pontos do recorte (a), e daí para fora o valor vizinho: na beirada ele não pode cair a zero."""
    sc = bpy.context.scene; cam = sc.camera; dep = bpy.context.evaluated_depsgraph_get(); M = cam.matrix_world; o_ = M.translation; volta = M.inverted(); gira = M.to_3x3(); f = cam.data.lens / cam.data.sensor_width; meus = set(objs); h, w = a.shape; z = np.full((-(-h // P), -(-w // P)), np.nan, np.float32)
    for j in range(z.shape[0]):
        for i in range(z.shape[1]):
            b = a[j * P:(j + 1) * P, i * P:(i + 1) * P]
            if b.max() < 0.5: continue
            k = int(b.argmax()); d = gira @ Vector((((rect[0] + i * P + k % b.shape[1] + 0.5) / W - 0.5) / f, (0.5 - (rect[1] + j * P + k // b.shape[1] + 0.5) / H) * H / W / f, -1.0)); d.normalize(); de = o_
            for _ in range(8):                                                         # vidro, e o que mais houver na frente, não conta
                ok, onde, _, _, ob, _ = sc.ray_cast(dep, de, d)
                if not ok: break
                if ob.original in meus: z[j, i] = -(volta @ onde).z; break
                de = onde + d * 0.004
    if not np.isfinite(z).any(): return None
    while True:
        falta = ~np.isfinite(z)
        if not falta.any(): return z
        v = np.pad(np.where(falta, 0, z), 1); q = np.pad((~falta).astype(np.float32), 1); viz = lambda t: t[:-2, 1:-1] + t[2:, 1:-1] + t[1:-1, :-2] + t[1:-1, 2:]; n = viz(q); pega = falta & (n > 0); z[pega] = (viz(v) / np.maximum(n, 1))[pega]


def grava_todos(objs, rect, pre):
    a = mascara(objs, rect, pre + ".todos_.png", 6); z = distancia(objs, a, rect); grava(a, pre + ".todos.png")
    if z is not None: np.save(pre + ".todos.npy", z.astype(np.float16))


def todos(R, func, aid, noite, qs, sai):
    """O recorte de todos os que estão na cena, nos quadros em que são mais de um."""
    pre = os.path.join(sai, f"{aid}_n{noite}"); rect = [int(v) for v in json.load(open(pre + ".json"))["rect"]]; m = base.Muda(); n = 0

    def de_outra_noite(i, quantos):                                                    # a mesma gente no mesmo lugar: vale o recorte de uma noite anterior
        for k in range(1, noite):
            o = os.path.join(sai, f"{aid}_n{k}"); a, b = f"{o}_{i}.gente.png", f"{pre}_{i}.gente.png"
            if not all(os.path.isfile(x) for x in (a, b, f"{o}_{i}.todos.npy", f"{o}_{i}.todos.png", o + ".gente.json")) or [int(v) for v in json.load(open(o + ".json"))["rect"]] != rect or json.load(open(o + ".gente.json")).get(i, {}).get("gente") != quantos: continue
            A, B = _abre(a)[:, :, 0], _abre(b)[:, :, 0]
            if A.shape == B.shape and (np.abs(A - B) > 0.35).mean() < 0.0004: [shutil.copy(f"{o}_{i}.todos.{e}", f"{pre}_{i}.todos.{e}") for e in ("png", "npy")]; return True
        return False
    for i, f in json.load(open(pre + ".gente.json")).items():
        if f.get("gente", 0) < 2 or aid in SO_UM or de_outra_noite(i, f["gente"]): continue
        antes = a_vista(); func(R, m, qs[int(i)]); bpy.context.view_layer.update(); objs = alvo(aid, antes); grava_todos(objs + [o for o in a_vista() - antes if o not in objs and junto(aid, o, f)], rect, f"{pre}_{i}"); m.desfazer(); n += 1
    return n


def cena(R, func, aid, noite, qs, sai, tipo="", muda=None, feitas=None):
    """Os recortes de uma aparição numa noite. Devolve quantos fez. feitas = o que já se refez dela em noites anteriores, com os recortes velhos: onde os velhos eram iguais, o novo também é."""
    info = os.path.join(sai, f"{aid}_n{noite}.json"); j = json.load(open(info))
    if "igual" in j: return 0
    rect = [int(v) for v in j["rect"]]; F = {}; m = muda or base.Muda(); inteiro = aid in INTEIRO or aid in TUDO or aid in MEXIDO; pre = os.path.join(sai, f"{aid}_n{noite}"); n = 0; us = quais(tipo, qs)
    velhos = {i: _abre(f"{pre}_{i}.gente.png")[:, :, 0] for i in us if feitas is not None and os.path.isfile(f"{pre}_{i}.gente.png")}

    def de_antes(i):
        for k, r, v, G in feitas or ():
            if r != rect or i not in v or i not in velhos or i not in G or v[i].shape != velhos[i].shape or (np.abs(v[i] - velhos[i]) > 0.35).mean() >= 0.0004: continue
            for e in ("gente.png", "todos.png", "todos.npy"):
                o = os.path.join(sai, f"{aid}_n{k}_{i}.{e}")
                if os.path.isfile(o): shutil.copy(o, f"{pre}_{i}.{e}")
            F[i] = G[i]; return True
        return False
    for i in us:
        if de_antes(i): continue
        antes = a_vista(); func(R, m, qs[i]); bpy.context.view_layer.update(); objs = alvo(aid, antes); n += 1
        if objs:
            f, dela = ficha(objs, inteiro); f.update({"olhos": []} if aid in SEM_OLHO and "olhos" in f else {}); dela = list(dela) + [o for o in a_vista() - antes if o not in dela and junto(aid, o, f)]; a = mascara(dela, rect, os.path.join(sai, f"_{aid}_{noite}.png")); cob = float((a > 0.5).mean())
            if cob > 0.0004: grava(a, f"{pre}_{i}.gente.png"); F[i] = dict(f, cobre=round(cob, 4))
            if cob > 0.0004 and f["gente"] > 1 and aid not in SO_UM: grava_todos(list(objs) + [o for o in dela if o not in objs], rect, f"{pre}_{i}")
        m.desfazer()
    if feitas is not None: feitas.append((noite, rect, velhos, F))
    with open(pre + ".gente.json", "w") as g: json.dump(F, g, separators=(",", ":"))
    [os.utime(f"{pre}_{i}.todos.{e}") for i in F for e in ("png", "npy") if os.path.isfile(f"{pre}_{i}.todos.{e}")]; return n      # são desta leva: todos=1 não precisa refazê-los


if __name__ == "__main__":
    import importlib
    A = sys.argv[sys.argv.index("--") + 1:]; kv = dict(a.split("=", 1) for a in A if "=" in a); nome = [a for a in A if "=" not in a][0]; so = kv["so"].split(",") if "so" in kv else None; T0 = time.time()
    D = os.path.join(base.RAIZ, "project", "data"); CAT = {a["id"]: a for a in json.load(open(os.path.join(D, "anomalies.json"), encoding="utf-8"))}; VIS = json.load(open(os.path.join(D, "visuais.json"), encoding="utf-8")); sai = kv.get("sai") or os.path.join(base.RAIZ, "build", "placas", nome)
    base.cena_nova(); mod = importlib.import_module("comodo_" + nome); mini = getattr(mod, "NOITE_MIN", 1); R = mod.monta(**({"ano": 1998} if nome == "vo" else {}))
    feitas = {}
    for noite in range(1, 4):
        if noite in getattr(mod, "ESTADOS", {}) and noite >= mini: mod.ESTADOS[noite](R)
        if noite < mini or str(noite) not in kv.get("noites", "1,2,3").split(","): continue
        for aid, func in mod.ANOM.items():
            if (so and aid not in so) or not (CAT.get(aid, {}).get("encara") or aid in MEXIDO or aid.startswith(("ela_", "vo_ela_"))): continue
            info = os.path.join(sai, f"{aid}_n{noite}.json"); arq = info[:-5] + ".gente.json"
            if "todos" in kv:
                if not os.path.isfile(arq) or "igual" in json.load(open(info)) or not any(f.get("gente", 0) > 1 for f in json.load(open(arq)).values()) or ("refaz" not in kv and all(os.path.isfile(k) and os.path.getmtime(k) >= os.path.getmtime(arq) for k in [f"{info[:-5]}_{i}.todos.npy" for i, f in json.load(open(arq)).items() if f.get("gente", 0) > 1])): continue
                t = time.time(); n = todos(R, func, aid, noite, getattr(mod, "QUADROS", {}).get(aid, [0]), sai); print("RECORTE %4.0fs %s %d: todos, %d quadro(s) em %.0fs" % (time.time() - T0, aid, noite, n, time.time() - t), flush=True); continue
            if not os.path.isfile(info) or ("refaz" not in kv and os.path.isfile(arq) and os.path.getmtime(arq) > os.path.getmtime(info)): continue
            t = time.time(); n = cena(R, func, aid, noite, getattr(mod, "QUADROS", {}).get(aid, [0]), sai, VIS.get(aid, {}).get("tipo", ""), feitas=feitas.setdefault(aid, []) if "refaz" in kv else None); print("RECORTE %4.0fs %s %d: %d quadro(s) em %.0fs" % (time.time() - T0, aid, noite, n, time.time() - t), flush=True)
    print("RECORTE PRONTO", nome, flush=True)
