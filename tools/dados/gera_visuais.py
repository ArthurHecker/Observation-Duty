#!/usr/bin/env python3
"""Escreve project/data/visuais.json: como cada anomalia aparece (o que não está aqui é troca simples de imagem)."""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import novas
R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FIXA = {"tipo": "recorte", "q": -1}                                                    # parada, no último quadro (o de frente para a câmera)
UMA = {"tipo": "recorte", "varia": True}                                               # parada, numa das poses, sorteada quando nasce
V = {
 # Quarto da Vó
 "vo_cadeira_balanca": {"tipo": "vaivem", "amp": 8.6, "periodo": 2.5, "entrada": 5.0, "som": "mic_range"},
 "vo_abajur": {"tipo": "luz", "pesos": {"lamp": 0.0}, "sem_arte": True},
 "vo_ela_sentada": FIXA, "vo_ela_em_pe": FIXA,
 "vo_calor": {"tipo": "calor", "sem_arte": True},
 # as manchas de calor, na imagem: x, y, raio x, raio y, quanto
 "gua_calor_parede": {"tipo": "calor", "sem_arte": True, "calor": [[0.69, 0.42, 0.013, 0.03, 1.0], [0.748, 0.41, 0.013, 0.03, 1.0], [0.718, 0.345, 0.015, 0.03, 0.9]]},
 "fre_calor_pneu": {"tipo": "calor", "sem_arte": True, "calor": [[0.515, 0.435, 0.024, 0.045, 1.0], [0.47, 0.6, 0.012, 0.015, 0.85], [0.435, 0.7, 0.014, 0.018, 0.95], [0.395, 0.81, 0.016, 0.022, 1.0]]},
 "sala_calor_sofa": {"tipo": "calor", "sem_arte": True, "calor": [[0.558, 0.366, 0.024, 0.036, 0.95], [0.607, 0.392, 0.024, 0.036, 1.0], [0.66, 0.427, 0.024, 0.038, 0.95]]},
 "coz_calor_mesa": {"tipo": "calor", "sem_arte": True, "calor": [[0.449, 0.504, 0.016, 0.024, 1.0], [0.515, 0.526, 0.016, 0.024, 1.0], [0.393, 0.668, 0.032, 0.046, 0.95]]},
 "jar_calor_terra": {"tipo": "calor", "sem_arte": True, "calor": [[0.364, 0.81, 0.02, 0.032, 1.0], [0.449, 0.819, 0.06, 0.042, 1.0], [0.575, 0.828, 0.08, 0.03, 0.9]]},
 "cor_calor_pes": {"tipo": "calor", "sem_arte": True, "calor": [[0.498, 0.595, 0.008, 0.013, 0.85], [0.517, 0.681, 0.01, 0.016, 0.9], [0.495, 0.776, 0.013, 0.021, 0.95], [0.524, 0.884, 0.016, 0.027, 1.0]]},
 "ban_calor_banheira": {"tipo": "calor", "sem_arte": True, "calor": [[0.522, 0.392, 0.022, 0.04, 1.0], [0.57, 0.422, 0.036, 0.042, 1.0], [0.619, 0.453, 0.034, 0.036, 0.9]]},
 "davi_calor_embaixo": {"tipo": "calor", "sem_arte": True, "calor": [[0.425, 0.595, 0.026, 0.03, 1.0], [0.485, 0.582, 0.042, 0.032, 1.0], [0.546, 0.552, 0.034, 0.03, 0.9]]},
 "vo_calor_cama": {"tipo": "calor", "sem_arte": True, "calor": [[0.279, 0.746, 0.032, 0.11, 1.0], [0.4, 0.797, 0.032, 0.11, 1.0]]},
 "por_calor_tijolo": {"tipo": "calor", "sem_arte": True, "calor": [[0.218, 0.293, 0.017, 0.036, 1.0], [0.218, 0.405, 0.034, 0.078, 1.0], [0.218, 0.56, 0.026, 0.1, 0.9]]},
 "sot_calor_bau": {"tipo": "calor", "sem_arte": True, "calor": [[0.396, 0.555, 0.04, 0.06, 1.0]]},
 "vo_alcapao_aberto": {"tipo": "sequencia", "dura": 6.0},
 # Sala
 "sala_luz_respira": {"tipo": "luz", "onda": {"lamp": [0.10, 1.05, 4.2]}, "sem_arte": True},
 "sala_relogio": {"tipo": "passos", "cada": 0.8, "som": "mic_relogio"}, "sala_cracha_azul": FIXA, "sala_velorio": FIXA,
 # Cozinha
 "coz_gavetas": {"tipo": "sequencia", "dura": 7.0},
 # Roubo: na imagem só fica o que eles reviraram, e vai aparecendo quando um deles chega ali. Os homens andam de verdade (core/ladroes.gd)
 "frente_bandidos": {"tipo": "gente", "sem_arte": True}, **{i: {"tipo": "funde"} for i in ("sala_bandidos", "sala_ladrao_tv", "coz_ladrao", "cor_ladrao", "vo_ladrao")},
 "coz_mastigar": {"tipo": "som", "sem_arte": True, "som": "mic_mastiga"}, "coz_agachado": FIXA,
 # Corredor
 "cor_vulto": {"tipo": "passos"},
 "cor_lampada": {"tipo": "pendulo_luz", "amp": 20.0, "periodo": 2.9, "som": "mic_corrente"},
 "cor_passos": {"tipo": "som", "sem_arte": True, "som": "mic_passos"},
 "cor_frio": {"tipo": "calor", "sem_arte": True},
 "cor_teto": FIXA,
 # Davi
 "davi_cavalinho": {"tipo": "vaivem", "amp": 11.0, "periodo": 1.7, "entrada": 5.0, "som": "mic_cavalinho"},
 "davi_mao": {**FIXA, "som": "mic_unhas"},
 "davi_caixinha": {"tipo": "recorte", "som": "mic_caixinha"}, "sala_radio": {"tipo": "recorte", "som": "mic_reza"},
 "davi_luz": {"tipo": "luz", "pesos": {"lamp": 0.0}, "sem_arte": True},
 # Frente
 "frente_balanco": {"tipo": "vaivem", "amp": 24.0, "periodo": 2.8, "entrada": 6.0, "som": "mic_corda"},
 "frente_portao": {"tipo": "vaivem_q", "ciclo": 5.5},
 "frente_janela_acesa": UMA,
 "frente_poste": {"tipo": "luz", "pesos": {"lamp": 0.0}, "sem_arte": True},
 # Porão
 "por_respira": {"tipo": "som", "sem_arte": True, "som": "mic_poco"}, "por_fotos_cairam": {"tipo": "passos"},
 "por_inquilino": UMA,
 # Guarita e a última casa
 **{"fim_" + k: {"tipo": "funde"} for k in ("vidro", "porta", "entra", "atras", "maos", "vira")},      # a derrota, vista pela CAM 0 (tela_gameover.gd)
 **{"gua_ela_%d" % k: {"tipo": "funde"} for k in (3, 4, 5, 6)},                                        # ela na rua, pelas costas, chegando na sua janela (cena_cam.gd)
 "guarita_outro": FIXA, "guarita_vazia": {"tipo": "recorte"}, "guarita_inclina": {"tipo": "recorte"}, "guarita_porta": {"tipo": "recorte"}, "guarita_telas": {"tipo": "recorte"},
 # Portas que se abrem devagar na sua frente
 "sala_porta_frente": {"tipo": "sequencia", "dura": 6.5}, "cor_porta_vo": {"tipo": "sequencia", "dura": 8.0},
 # Portas por onde a equipe passa
 "frente_porta": {"tipo": "aberta"},
 # A mesma porta, vista do outro cômodo (rooms.json, "portas"): a do Quarto da Vó aberta; a do Davi, que fica entreaberta, fechada
 "vo_porta": {"tipo": "aberta"}, "davi_porta_fecha": {"tipo": "aberta"},
 # No ar: "passo" é quanto dura cada um dos três instantes
 "coz_cadeiras_voam": {"tipo": "flutua"}, "coz_pratos_voam": {"tipo": "flutua", "passo": 1.2, "vai_e_volta": True}, "cor_mesa_voa": {"tipo": "flutua"}, "davi_cama_voa": {"tipo": "flutua", "passo": 1.8},
 "davi_pipa": {"tipo": "flutua", "passo": 1.7, "vai_e_volta": True}, "sala_poltrona_voa": {"tipo": "flutua", "passo": 1.7}, "vo_cadeira_voa": {"tipo": "flutua"}, "por_balde": {"tipo": "flutua", "passo": 1.3}, "frente_banco_voa": {"tipo": "flutua", "passo": 1.6},
 # Um pouco mais perto cada vez que você volta à câmera
 "cor_cadeira_rodas": {"tipo": "passos"}, "cor_bola": {"tipo": "passos"}, "frente_anao": {"tipo": "passos"},
 # Andando na sua frente
 "davi_trem": {"tipo": "passos", "cada": 0.55, "som": "mic_trem"}, "sala_roca": {"tipo": "passos", "cada": 0.14, "som": "mic_roca"},
 "sala_tv": {"tipo": "passos", "cada": 0.22, "som": "mic_chiado"}, "sala_tv_rosto": {**FIXA, "som": "mic_chiado"},
 "vo_lampada": {"tipo": "pendulo_luz", "amp": 7.0, "periodo": 2.6, "som": "mic_corrente"},
 # Lâmpadas
 "coz_luz": {"tipo": "luz", "pesos": {"lamp": 0.0}, "sem_arte": True}, "cor_luz": {"tipo": "luz", "pesos": {"lamp": 0.0}, "sem_arte": True}, "por_luz": {"tipo": "luz", "onda": {"lamp": [0.02, 1.1, 2.6]}, "sem_arte": True},
 "casa_olha": {"tipo": "recorte"}, "casa_balanca": {"tipo": "vaivem", "amp": 5.0, "periodo": 3.2, "entrada": 3.0},
 # Só no microfone
 "sala_choro": {"tipo": "som", "sem_arte": True, "som": "mic_choro"}, "vo_reza": {"tipo": "som", "sem_arte": True, "som": "mic_reza"}, "davi_canta": {"tipo": "som", "sem_arte": True, "som": "mic_canta"},
 # Interferência
 "int_repete": {"tipo": "camera", "modo": "repete", "sem_arte": True}, "int_gira": {"tipo": "camera", "modo": "gira", "sem_arte": True},
 "int_rosto_lente": {"tipo": "camera", "modo": "rosto", "sem_arte": True}, "int_dia": {"tipo": "camera", "modo": "dia", "sem_arte": True},
 "int_data": {"tipo": "camera", "modo": "letras", "sem_arte": True}, "int_hora": {"tipo": "camera", "modo": "letras", "sem_arte": True}, "int_gemeo": {"tipo": "camera", "modo": "gemeo", "sem_arte": True},
 "cam_fora": {"tipo": "camera", "modo": "fora", "sem_arte": True},                      # sem vídeo, até alguém reportar
 "ela_anda": {"tipo": "ela_anda", "sem_arte": True}, "lav_quarto": {"tipo": "ator", "sem_arte": True},
}
# ── câmera fantasma ──
# "fantasma": a figura de data/fantasmas.json que está ali. modo: encara (parada, de frente para a câmera) | passos (mais perto a cada visita) | parado (no primeiro quadro) | anda (um quadro atrás do outro, em "periodo" segundos) | balanca (junto com o móvel)
# livre: senta no móvel, então nada do cômodo a esconde. Quem não tem "tipo: fantasma" existe na imagem comum, e a câmera mostra quem está mexendo: esse nunca olha para você (quadros[0]).
# Só quem é ocorrência da câmera fantasma encara (quadros[1]): é por isso que se sabe quem reportar. Os da casa que não são ocorrência estão em data/moradores.json.
F = lambda fig, modo="encara", **k: {"fig": fig, "modo": modo, **k}
SO = {"vo_fant_olavo": F("vo_olavo", livre=True), "sala_fant_olavo": F("sala_poltrona", quadros=[0, 1], livre=True), "coz_fant_rosa": F("coz_rosa"), "frente_fant_rosa": F("frente_rosa"), "frente_fant_cortejo": F("frente_cortejo", quadros=[0, 2]),
      "sala_fant_familia": F("sala_familia"), "cor_fant_doze": F("cor_doze", "passos"), "davi_fant_vo": F("davi_vo", livre=True), "davi_fant_menina": F("davi_menina"), "por_fant_vigias": F("por_vigias")}
# noites: a cadeira da Vó fica virada para a parede na Noite 2, e quem senta nela também. Na mesma noite ela volta ao lugar de 1979 (evidência E6): a Vó junto.
QUEM = {"vo_cadeira_balanca": F("vo_balanca", "balanca", livre=True, noites={"2": "vo_costas"}), "vo_cadeira_volta": F("vo_balanca", quadros=[4, 13], livre=True), "davi_cavalinho": F("davi_cavalo", "balanca", livre=True), "frente_balanco": F("frente_pneu", "balanca", livre=True), "vo_cadeira_camera": F("vo_camera", "parado", livre=True),
        "sala_roca": F("sala_roca"), "cor_cadeira_rodas": F("cor_rodas", "passos", quadros=[0, 3, 4], livre=True), "sala_tv": F("sala_poltrona", quadros=[2, 1], livre=True), "sala_tv_rosto": F("sala_poltrona", quadros=[2, 1], livre=True), "coz_fogao": F("coz_rosa"), "coz_bule": F("coz_rosa"),
        "sala_natal": F("sala_celia79", livre=True), "coz_sal_cadeira": F("coz_voce", livre=True), "vo_pratos": F("vo_braco", livre=True), "frente_porta_fundos": F("frente_ademar", livre=True),      # quatro cenas da história com alguém que só a câmera fantasma mostra
        "vo_1979": F("vo_dois", livre=True)}                                                 # a noite da foto: na imagem comum só ela; na câmera fantasma, os dois que ninguém convidou, como em assets/foto/dois.webp
for b in novas.le():                                                                      # as fichas novas dizem elas mesmas como se mexem
    if "visual" in b: V[b["id"]] = b["visual"]
for k, f in SO.items(): V[k] = {"tipo": "fantasma", "sem_arte": True, "fantasma": f}
for k, f in QUEM.items(): V.setdefault(k, {"tipo": "recorte"})["fantasma"] = f
json.dump(V, open(os.path.join(R, "project", "data", "visuais.json"), "w", encoding="utf-8"), ensure_ascii=False, indent="\t"); print(len(V), "visuais")
