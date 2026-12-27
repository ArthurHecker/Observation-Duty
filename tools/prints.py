#!/usr/bin/env python3
"""Prints finais, todos de uma vez, no jogo de verdade.
    python3 tools/prints.py                 todas as etapas → docs/prints/etapa_N/*.jpg e docs/prints/loja/*.png
    python3 tools/prints.py etapa_3 loja    só esses grupos
    python3 tools/prints.py etapa_4 porta   só os prints da etapa 4 que têm "porta" no nome
    python3 tools/prints.py resumo          só remonta docs/prints/resumo.jpg com os prints que já existem
Cada item é um pedido do tests/foto.gd (lá estão as chaves). Eventos: !ev:<id em data/events.json>."""
import json, os, subprocess, sys, tempfile
from PIL import Image
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); SAIDA = os.path.join(RAIZ, "docs", "prints")
VISTO = {"prologo": True, "tutorial": True, "aviso": True, "noite": 3, "jogadas": 3}
TODAS = [f"E{i}" for i in range(1, 13)]


def jogo(nome, noite, chama, **k):
    """chama com HUD = sem legenda nenhuma por cima da imagem."""
    p = dict(VISTO); p.update(k.pop("perfil", {}))
    if HUD in chama: chama = [c for c in chama if c != HUD]; k.setdefault("opcoes", {"legendas": False}); k.setdefault("limpa", True)
    elif chama and chama[0].startswith("!hora"): chama = [chama[0], "!legenda"] + chama[1:]          # a fala da meia-noite não vale para a hora do print
    return dict(nome=nome, tela="jogo", dados={"noite": noite, "semente": k.pop("semente", 7)}, perfil=p, chama="+".join(chama), entre=k.pop("entre", 0.6), espera=0.8, **k)


def cam(nome, comodo, noite, **k): return dict(nome=nome, tela="camera", comodo=comodo, noite=noite, espera=1.0, **k)


def tela(nome, t, dados=None, **k):
    p = dict(VISTO); p.update(k.pop("perfil", {}))
    return dict(nome=nome, tela=t, dados=dados or {}, perfil=p, espera=k.pop("espera", 1.5), **k)


HUD = "sem legenda"
LAUDO = {"noite": 1, "nota": {"letra": "A", "total": 11, "resolvidas": 10, "erros": 1, "perto": 3}, "novas": ["E1", "E3"],
         "laudos": [{"hora": h, "comodo": c, "linha": l} for h, c, l in (("00:52", "cozinha", "LAUDO_coz_geladeira"), ("01:37", "sala", "LAUDO_sala_poltrona_camera"), ("02:20", "corredor", "LAUDO_cor_crucifixo"), ("03:41", "vo", "LAUDO_vo_cadeira_balanca"), ("04:28", "frente", "LAUDO_frente_vulto_rua"))]}

VISTAS = """coz_geladeira sala_poltrona_camera sala_radio jar_casinha_porta jar_cabecas sala_cortina_alguem vo_velas vo_bau vo_quadros jar_urubus sala_santo sala_malas
    vo_tres vo_cadeira_volta sala_tv_rosto vo_vigia_cadeira""".split()
NOTAS = {k: {"v": 80.0, "l": l} for k, l in (("1", "A"), ("2", "B"), ("3", "B"), ("p1", "C"))}

GRUPOS = {
    "etapa_1": [
        cam("cam6_noite1", "vo", 1), cam("cam2_noite1", "sala", 1),
        cam("cam6_cadeira_balancando", "vo", 1, anom="vo_cadeira_balanca:3"), cam("cam6_abajur_apagado", "vo", 1, anom="vo_abajur:3"),
        cam("cam6_ela_em_pe", "vo", 2, anom="vo_ela_em_pe:3"), cam("cam2_poltrona_virada", "sala", 1, anom="sala_poltrona_camera:3")],
    "etapa_2": [
        jogo("jogo", 1, ["!hora:00:40", "vai:sala", HUD]), jogo("decore_a_casa", 2, ["!hora:00:02", "vai:sala", "!espera:1.5", HUD], limpa=False), jogo("alfinete", 1, ["!hora:00:40", "vai:cozinha", "sim.nasce_id:coz_geladeira", HUD, "!mira:coz_geladeira:0.7"]),
        jogo("ela_ao_longe", 1, ["!hora:01:20", "vira:janela", HUD, "cerco:2:0.3", "!espera:3"]), jogo("ela_perto", 2, ["!hora:02:20", "vira:janela", HUD, "cerco:4:0.3", "!espera:3"]), jogo("ela_no_vidro", 2, ["!hora:02:20", "vira:janela", HUD, "cerco:5:0.35", "!espera:4"]),
        jogo("ela_atras_de_voce", 2, ["!hora:02:20", "vai:guarita", "chega:true", HUD, "cerco:5:0.3", "!espera:7"]), jogo("camera_fantasma", 2, ["!hora:02:20", "vai:vo", "sim.nasce_id:vo_cadeira_balanca", "chega:true", "_ferramenta:fant", "!espera:5", HUD]),
        jogo("sinal_perdido", 1, ["!hora:01:10", "vai:cozinha", "sim.nasce_id:coz_geladeira", "!aponta:coz_geladeira", "!anda:9", HUD]),
        jogo("mapa", 2, ["!hora:03:20", HUD, "_abre_mapa:true"]),
        jogo("guarita_mesa", 1, ["!hora:00:30", "vira:mesa", HUD], entre=1.2),
        jogo("guarita_janela", 1, ["!hora:00:30", "vira:mesa", "vira:janela", HUD], entre=1.2), tela("laudo", "laudo", LAUDO, perfil={"evidencias": LAUDO["novas"]})],
    "etapa_3": [
        tela("aviso", "aviso", perfil={"aviso": False}), tela("menu", "menu", espera=3), tela("prologo_manha", "prologo", espera=6, perfil={"prologo": False}),
        *[tela("prologo_" + n, "prologo", espera=1, perfil={"prologo": False}, chama="!chega+" + c) for n, c in (("chegada", "!espera:5"), ("mesa", "_abre_foto+!espera:6"), ("pasta", "_abre_foto+!ate:_dica.visible+!espera:0.6"),
            ("foto", "_abre_foto+!ate:_dica.visible+_abre_foto+!espera:7"), ("verso", "_abre_foto+!ate:_dica.visible+_abre_foto+!espera:3+_visor.vira+!espera:1"), ("vira_camera", "_abre_foto+!ate:_dica.visible+_abre_foto+!espera:2+_vira_camera+!espera:1.45"))],
        jogo("tutorial", 1, ["!anda:24", "!acha", "!espera:1.5"], perfil={"tutorial": False}),
        *[cam(f"cam{n}_{c}", c, 1) for n, c in ((0, "guarita"), (1, "frente"), (2, "sala"), (3, "cozinha"), (4, "corredor"), (6, "vo"))],
        jogo("lavadores_no_jardim", 1, ["!hora:00:50", "vai:frente", "sim.nasce_id:sala_poltrona_camera", "!aponta:sala_poltrona_camera", "!lav:frente:0.9", HUD]),
        jogo("lavadores_na_sala", 1, ["!hora:00:50", "vai:sala", "sim.nasce_id:cor_crucifixo", "!aponta:cor_crucifixo", "!lav:sala:0.75", HUD]),
        jogo("interfone_chamando", 1, ["!hora:01:38", "vai:sala", "!ev:nelson_1", "!espera:1.5"], opcoes={"sem_piscar": True}), jogo("nelson_no_interfone", 1, ["!hora:01:40", "vira:mesa", "!ev:nelson_1", "gua.toca:interfone", "!espera:4", HUD]),
        jogo("infravermelho", 1, ["!hora:02:00", "!ev:ir", "vai:vo", "_liga:ir:true", HUD]), jogo("riscos_no_corredor", 1, ["!hora:03:10", "vai:corredor", "sim.nasce_id:cor_riscos", HUD]),
        jogo("cadeira_as_0333", 1, ["!hora:03:33", "vai:vo", "sim.nasce_id:vo_cadeira_balanca", HUD]), jogo("retrato_da_rosa", 1, ["!hora:05:02", "!calma", "vai:vo", "sim.nasce_id:vo_pano_luto", "!espera:2.5", HUD]),
        jogo("bilhete_na_cadeira", 1, ["!hora:02:20", "vai:guarita", "_zoom:2.6:Vector2(0.44, 0.52)", HUD]), jogo("manual", 1, ["!hora:00:30", "vira:mesa", "gua.toca:manual", HUD], entre=1.0),
        tela("derrota_caindo", "gameover", {"noite": 1, "hora": "04:26"}, espera=0.5, chama="pula:30.05+!espera:0.5"), tela("derrota_foto", "gameover", {"noite": 1, "hora": "04:26"}, espera=0.5, chama="pula:43+!espera:0.6")],
    "etapa_4": [
        cam("dia1_zefa_e_os_espelhos", "sala", 1, cena="1:2"), cam("dia1_a_cadeira_e_virada", "vo", 1, cena="1:1"), tela("dia1_laudo", "dia", {"dia": 1}, espera=0.3, chama="_papel+!espera:1.6"),
        cam("cam5_davi", "davi", 2), cam("cam6_noite2", "vo", 2), cam("cam3_noite2", "cozinha", 2),
        jogo("foto_noite2", 2, ["!hora:00:10", "vira:mesa", "gua.toca:pasta", HUD], entre=1.2), jogo("desenho_do_davi", 2, ["!hora:00:45", "vai:davi", "sim.nasce_id:davi_desenho", HUD]),
        jogo("potes_na_geladeira", 2, ["!hora:01:05", "vai:cozinha", "sim.nasce_id:coz_potes", HUD]), jogo("cracha_azul", 2, ["!hora:01:30", "vira:mesa", "!ev:cracha", "gua.toca:interfone", "!espera:4", HUD]),
        jogo("alguem_na_sua_cadeira", 2, ["!hora:02:00", "!calma", "vai:guarita", "!ev:outro", "!espera:5", HUD]), jogo("bandidos_no_muro", 2, ["!hora:02:15", "!calma", "vai:frente", "!ev:roubo_teto", "!anda:4", "!espera:1", HUD]),
        jogo("homem_no_vidro", 2, ["!hora:02:15", "!calma", "vira:mesa", "vira:janela", "!ev:roubo_teto", "!roubo:casa", "!espera:10", HUD]), jogo("so_ficou_a_mao", 2, ["!hora:02:15", "!calma", "vira:mesa", "vira:janela", "!ev:roubo_teto", "!roubo:casa", "!espera:10", "!anda:60", "!espera:2.2", "!legenda", HUD]), jogo("cadeira_voltou", 2, ["!hora:03:34", "vai:vo", "sim.nasce_id:vo_cadeira_volta", HUD]),
        jogo("quadro_de_luz", 2, ["!hora:04:00", "vira:mesa", "!ev:queda", "!espera:1.5", "vira:janela", "gua.toca:quadro", HUD], entre=1.0), jogo("ela_no_tapete", 2, ["!hora:04:41", "vai:vo", "sim.nasce_id:vo_ela_em_pe", HUD]),
        jogo("ela_no_infravermelho", 2, ["!hora:04:41", "vai:vo", "sim.nasce_id:vo_ela_em_pe", "_liga:ir:true", HUD])],
    "etapa_5": [
        cam("dia2_o_alcapao", "vo", 2, cena="2:2"), cam("dia2_no_porao", "porao", 3, cena="2:2"), tela("dia2_laudo", "dia", {"dia": 2}, espera=0.3, chama="_papel+!espera:1.6"),
        cam("cam7_porao", "porao", 3), cam("cam6_noite3", "vo", 3), cam("cam4_noite3", "corredor", 3), jogo("manual_noite3", 3, ["!hora:00:10", "vira:mesa", "gua.toca:manual", HUD], entre=1.0),
        jogo("foto_noite3", 3, ["!hora:00:10", "vira:mesa", "gua.toca:pasta", HUD], entre=1.2), jogo("quinta_foto", 3, ["!hora:00:32", "vai:porao", "sim.nasce_id:por_quinta_foto", HUD]),
        jogo("interferencia_1979", 3, ["!hora:01:01", "vai:vo", "sim.nasce_id:vo_1979", "!espera:1", HUD]), jogo("termica", 3, ["!hora:01:10", "vai:vo", "sim.nasce_id:vo_calor", "_liga:term:true", HUD]),
        jogo("voz_no_portao", 3, ["!hora:02:00", "vira:mesa", "!ev:davi_voz", "gua.toca:interfone", "!espera:4", HUD]),
        jogo("cadeira_para_a_camera", 3, ["!hora:03:01", "vai:vo", "sim.nasce_id:vo_cadeira_camera", HUD]),
        *[cam(f"ela_{c}", c, 3, anom=f"ela_{c}:3") for c in ("sala", "corredor", "cozinha", "davi", "frente")],
        jogo("cadeira_vazia", 3, ["!hora:03:50", "!calma", "vai:guarita", "!ev:vazia", "!espera:4", HUD]), jogo("nelson_com_medo", 3, ["!hora:04:05", "vira:mesa", "!ev:nelson_2", "gua.toca:interfone", "!espera:4", HUD]),
        cam("o_quinto_na_van", "frente", 3, anom="frente_quinto:3"), cam("o_quarto_no_canto", "sala", 3, atores=[{"fig": "lavador1", "n": 0, "x": 4.55, "y": 3.35, "z": 0, "rz": -10, "olha": 1.0}]),
        jogo("escolha_0559", 3, ["!hora:05:59", "!ev:escolha", "vai:guarita", "!espera:3", "!legenda"]), jogo("desligar_tudo", 3, ["!hora:05:59", "!ev:escolha", "vira:mesa", "vira:janela", "gua.toca:quadro", "!espera:1", HUD], perfil={"evidencias": TODAS}, entre=1.0),
        *[tela(f"final_transferencia_{i}", "final", {"final": "transferencia"}, espera=s) for i, s in ((1, 3), (2, 8.5), (3, 16), (4, 22))],
        *[tela(f"final_lavado_{i}", "final", {"final": "lavado"}, espera=s) for i, s in ((1, 2), (2, 9), (3, 17))],
        *[tela(f"final_olhos_{i}", "final", {"final": "olhos"}, espera=0.3, chama=f"_amanhece+!espera:{s}", perfil={"evidencias": TODAS}, opcoes={"legendas": False}) for i, s in ((1, 10), (2, 19.8), (3, 30))]],
    "etapa_6": [
        tela("noites", "noites", perfil={"finais": ["transferencia", "olhos"], "melhor": NOTAS}), tela("noites_modo_de_teste", "noites", perfil={"noite": 1, "melhor": {"1": NOTAS["1"]}}, opcoes={"fps": True}), tela("arquivo", "arquivo", perfil={"evidencias": TODAS, "fichas": ["vo_cadeira_balanca", "vo_ela_em_pe", "sala_poltrona_camera", "coz_geladeira"]}, espera=2.5),
        tela("arquivo_ocorrencias", "arquivo", perfil={"evidencias": TODAS, "fichas": VISTAS}, espera=0.8, chama="_abre:anom+!espera:2"),
        tela("opcoes", "opcoes"), tela("creditos", "creditos", espera=4), tela("menu_en", "menu", lingua="en", espera=3), jogo("jogo_en", 2, ["!hora:01:10", "vai:sala"], lingua="en"),
        jogo("manual_en", 3, ["!hora:01:10", "vira:mesa", "gua.toca:manual", HUD], lingua="en", entre=1.0), tela("laudo_en", "laudo", LAUDO, lingua="en", perfil={"evidencias": LAUDO["novas"]}), jogo("letra_grande", 1, ["!hora:01:00", "vai:sala", "!ev:celia_1", "!espera:1"], opcoes={"tam_legenda": 2})],
    "etapa_7": [                                                 # o que entrou em 23 e 24-12: só a hora, visita no interfone, roubos e aparições paradas
        jogo("so_a_hora", 1, ["!hora:02:20", "vai:sala", HUD]), jogo("visita_no_interfone", 1, ["!hora:03:50", "!calma", "vai:guarita", "!ev:nelson_1", "!espera:4", HUD]),
        *[jogo(n, k, ["!hora:" + h, "vai:" + c, "sim.nasce_id:" + a, "!espera:0.8", HUD]) for n, k, h, c, a in (
            ("roubo_1_no_sofa", 1, "03:05", "sala", "sala_ladrao_sofa"), ("roubo_no_teto", 2, "03:05", "corredor", "cor_ladrao_teto"), ("roubo_facas", 2, "03:05", "cozinha", "coz_ladrao_facas"),
            ("roubo_bau", 2, "03:05", "vo", "vo_ladrao_bau"), ("roubo_armario", 2, "03:05", "davi", "davi_ladrao_armario"), ("roubo_velas", 2, "03:05", "frente", "frente_ladrao_morto"), ("roubo_poco", 3, "03:05", "porao", "por_ladrao_poco"),
            ("mulher_comprida", 2, "04:05", "corredor", "cor_comprida"), ("dobrada_para_tras", 2, "04:05", "corredor", "cor_ponte"), ("sem_rosto", 2, "04:05", "sala", "sala_sem_rosto"), ("jantar", 2, "04:05", "cozinha", "coz_jantar"),
            ("maos_embaixo_da_cama", 3, "04:05", "davi", "davi_maos_cama"), ("encapuzados", 2, "04:05", "vo", "vo_encapuzados"), ("de_pe_no_canto", 3, "04:05", "porao", "por_no_canto"), ("maos_na_terra", 2, "04:05", "frente", "frente_maos_terra"))]],
    "etapa_8": [                                                 # 24-12: a mesma porta nas duas câmeras, ela na rua, a derrota nova, os dois ao lado da Vó e uma cena da história por cômodo
        jogo("porta_aberta_no_corredor", 2, ["!hora:02:20", "vai:corredor", "sim.nasce_id:cor_porta_vo", "!espera:0.8", HUD]), jogo("a_mesma_porta_no_quarto", 2, ["!hora:02:20", "vai:vo", "sim.nasce_id:cor_porta_vo", "!espera:0.8", HUD]),
        *[jogo(f"ela_na_rua_{i}", 2, ["!hora:02:20", "vira:janela", HUD, f"cerco:{i}:0.3", "!espera:3"]) for i in (1, 2, 3, 4)],
        *[tela("derrota_" + n, "gameover", {"noite": 1, "hora": "04:26"}, espera=0.5, chama=f"pula:{t}+!espera:0.6") for n, t in (("1_no_vidro", 5.8), ("2_na_porta", 8.0), ("3_entrou", 10.0), ("4_atras", 12.2), ("5_as_maos", 14.6), ("6_ouvido", 17.2), ("7_o_rosto", 21.2), ("8_reflexo", 28.6))],
        jogo("1979_na_camera_fantasma", 3, ["!hora:01:01", "vai:vo", "sim.nasce_id:vo_1979", "chega:true", "_ferramenta:fant", "!espera:5", HUD]),
        *[jogo("historia_" + a, k, ["!hora:04:05", "vai:" + c, "sim.nasce_id:" + a, "!espera:0.8", HUD]) for k, c, a in ((2, "frente", "frente_fila"), (3, "sala", "sala_moedas"), (2, "cozinha", "coz_tabuas"), (3, "corredor", "cor_quatro_costas"), (2, "davi", "davi_cabana"), (2, "vo", "vo_rosa_morta"), (3, "porao", "por_olavo"))]],
    "etapa_9": [                                                 # 25 a 27-12: três câmeras novas, vinte aparições a mais por cômodo, o olhar que é percebido e a câmera que sai do ar
        cam("cam8_banheiro", "banheiro", 1), cam("cam9_jardim", "jardim", 2), cam("cam10_sotao", "sotao", 3),
        *[jogo(f"{c}_{n}", k, ["!hora:04:05", "vai:" + c, "sim.nasce_id:" + a, "!anda:14", "!espera:0.8", HUD], limpa=a != "gua_tres") for k, c, a, n in (          # a dos três vigias mostra a dica de não encarar
            (2, "banheiro", "ban_velhas", "as_velhas"), (2, "banheiro", "ban_corpo", "o_corpo"), (2, "jardim", "jar_cao_gente", "o_cao"), (3, "jardim", "jar_gigante", "o_gigante"), (3, "sotao", "sot_folia", "a_folia"), (3, "sotao", "sot_boneca_grande", "a_boneca"),
            (2, "guarita", "gua_mesa", "em_cima_da_mesa"), (3, "guarita", "gua_tres", "os_tres_vigias"), (2, "frente", "frente_rosto_arvore", "o_rosto_na_arvore"), (3, "frente", "frente_mula", "a_mula"), (2, "sala", "sala_boi", "o_boi"), (2, "cozinha", "coz_padeiro", "o_padeiro"),
            (3, "corredor", "cor_meninas", "as_meninas"), (3, "davi", "davi_montado", "montado"), (3, "vo", "vo_mosquiteiro", "o_mosquiteiro"), (3, "porao", "por_guardados", "os_guardados"))],
        *[cam(f"encarar_{i}", "porao", 3, anom="por_sapo:12", **e) for i, e in ((1, {}), (2, {"encara": "1:0.95"}), (3, {"encara": "2:0.95"}))],
        jogo("ladrao_na_sala", 1, ["!hora:02:15", "vai:sala", "!ev:roubo_1", "!anda:75", "!espera:1.5", HUD]), jogo("camera_fora_do_ar", 2, ["!hora:02:15", "vai:cozinha", "!nasce:cam_fora:cozinha", "!espera:1", HUD], limpa=False)],
    "loja": [
        jogo("1_ela_no_quarto", 2, ["!hora:04:41", "vai:vo", "sim.nasce_id:vo_ela_em_pe", HUD]), jogo("2_lavadores", 1, ["!hora:01:32", "vai:sala", "sim.nasce_id:cor_crucifixo", "!aponta:cor_crucifixo", "!lav:sala:0.75", HUD]),
        jogo("3_alfinete", 2, ["!hora:02:20", "vai:cozinha", "sim.nasce_id:coz_geladeira", HUD, "!mira:coz_geladeira:0.7"]), jogo("4_guarita", 1, ["!hora:00:30", "vira:mesa", HUD], entre=1.2),
        jogo("5_interfone", 2, ["!hora:01:30", "vira:mesa", "!ev:cracha", "gua.toca:interfone", "!espera:4", HUD]), jogo("6_corredor", 3, ["!hora:03:20", "vai:corredor", "sim.nasce_id:cor_teto", HUD]),
        jogo("7_porao", 3, ["!hora:02:30", "vai:porao", "sim.nasce_id:por_inquilino", "!anda:26", "!espera:1.5", HUD]), jogo("8_janela", 2, ["!hora:02:20", "vira:janela", HUD, "cerco:4:0.3", "!espera:3"])]}
GRUPOS["loja_en"] = [dict(x, lingua="en") for x in GRUPOS["loja"]]


RESUMO = ["etapa_3/menu.jpg", "etapa_3/prologo_foto.jpg", "loja/1_ela_no_quarto.png", "loja/2_lavadores.png", "etapa_2/ela_atras_de_voce.jpg", "etapa_4/cracha_azul.jpg",
          "etapa_2/guarita_mesa.jpg", "etapa_8/historia_sala_moedas.jpg", "etapa_7/roubo_no_teto.jpg", "loja/7_porao.png", "loja/8_janela.png", "etapa_8/derrota_7_o_rosto.jpg"]


def resumo():
    """O jogo numa folha só: 12 telas."""
    f = Image.new("RGB", (2400, 1800))
    for i, n in enumerate(RESUMO): f.paste(Image.open(os.path.join(SAIDA, n)).convert("RGB").resize((800, 450), Image.LANCZOS), (i % 3 * 800, i // 3 * 450))
    f.save(os.path.join(SAIDA, "resumo.jpg"), quality=88); print("ok resumo.jpg")


def main():
    if sys.argv[1:] == ["resumo"]: return resumo()
    quer = [a for a in sys.argv[1:] if a in GRUPOS] or list(GRUPOS); filtro = [a for a in sys.argv[1:] if a not in GRUPOS]
    for g in quer:
        itens = [i for i in GRUPOS[g] if not filtro or any(f in i["nome"] for f in filtro)]
        if not itens: continue
        d = os.path.join(SAIDA, g); os.makedirs(d, exist_ok=True)
        if not filtro: [os.remove(os.path.join(d, n)) for n in os.listdir(d) if n.endswith((".jpg", ".png")) and os.path.splitext(n)[0] not in {i["nome"] for i in GRUPOS[g]}]      # o que não está mais na lista sai da pasta
        with tempfile.TemporaryDirectory() as t:
            lista = [{**{k: v for k, v in i.items() if k != "nome"}, "saida": os.path.join(t, i["nome"] + ".png")} for i in itens]; arq = os.path.join(t, "album.json"); json.dump(lista, open(arq, "w"), ensure_ascii=False)
            r = subprocess.run([os.path.join(RAIZ, "tools", "foto.sh"), os.path.join(t, "x.png"), "album=" + arq], env={**os.environ, "XDG_DATA_HOME": t, "LIMITE": str(max(int(os.environ.get("LIMITE", 0)), 120 + 45 * len(itens)))}, capture_output=True, text=True)
            erros = [l for l in r.stdout.splitlines() if "SCRIPT ERROR" in l or "sem placa" in l]
            for i in lista:
                n = os.path.basename(i["saida"])[:-4]
                if not os.path.isfile(i["saida"]): print("FALTOU", g, n); continue
                im = Image.open(i["saida"]).convert("RGB")
                if g.startswith("loja"): im.save(os.path.join(d, n + ".png"), optimize=True)
                else: im.save(os.path.join(d, n + ".jpg"), quality=88)
                print("ok", g, n)
            for e in erros: print("  ", e)


if __name__ == "__main__": main()
