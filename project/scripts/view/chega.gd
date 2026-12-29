class_name Chega
extends RefCounted
## Quem percebe você se mexe de verdade na imagem. Ela entorta o pescoço, se inclina e, se houver chão livre, vem andando aos trancos.
## O tamanho é sempre o de uma pessoa naquele lugar: só o rosto chega à lente, e aí a imagem do cômodo já não a mostra. Não há quadro
## novo nenhum: é o recorte exato da pessoa (tools/blender/recorte.py) entortado entre duas pontas, a cabeça e os pés, por shaders/chega.gdshaderinc.

const ASP := 0.5625
const MAIOR := 1.30                        # quem vem andando pelo chão cresce no máximo este tanto, da cabeça aos pés
const PAIRA := 1.20                        # e quem só a câmera fantasma mostra, este
const SO_CABECA := 0.063                  # menos do que isto da cabeça ao fim do corpo: é uma cabeça solta
const PARADAS := ["por_maos_terra", "coz_cabecas", "sot_bolas_rosto", "sot_maos_telha", "ban_maos", "davi_olho", "davi_janela", "jar_maos_canteiro", "coz_rosto_janela", "cor_buraco", "davi_mao", "davi_maos_cama", "davi_roupas_pes", "davi_boca_cama",
	"sot_berco_mao", "sot_marimbondo", "sot_poltrona", "por_emparedado", "por_panela", "por_empurra", "frente_lavadores", "frente_espiam", "frente_mula", "gua_van_rosto", "gua_maos_vidro", "sot_rosto_janela", "cor_maos_paredes", "sala_maos_sofa",
	"sala_relogio_rosto", "frente_rosto_arvore", "coz_amarrados", "gua_virado", "gua_pescoco", "gua_vazio", "gua_porta_dedos", "ban_porta", "sala_velorio", "coz_boca_costurada", "jar_troca", "sot_noiva_anda", "sot_costura", "por_caixao",
	"por_ladrao_poco", "vo_vigia_cadeira", "cor_retrato_sai", "cor_parede_rosto", "cor_menina_parede", "coz_fila_fora", "coz_lad_forno", "coz_lad_pia", "coz_mesa_levanta", "coz_pia_porta", "coz_geladeira_funda", "davi_braco_janela", "davi_cama",
	"davi_espia_porta", "davi_invertida", "davi_lad_embaixo", "davi_olhos_cama", "davi_palhaco", "davi_pernas", "davi_marionete", "davi_roda", "davi_travesseiro", "sala_janela_gente", "sala_caixote", "sala_tapete", "cor_lad_dois", "cor_olhos_fundo",
	"coz_debaixo_mesa", "vo_bau_fundo", "vo_bracos_alcapao", "vo_cama_cheia", "vo_ela_cama", "vo_ladrao_bau", "vo_maos", "vo_pes_cortina", "vo_tapete_sobe", "vo_defunto_cama", "coz_bracos", "fre_vidro", "frente_vizinho", "fre_vizinhos",
	"frente_varal", "fre_poste_rosto", "frente_maos_terra", "jar_carrinho_corpo", "jar_corrente", "jar_fila_cerca", "jar_gigante", "jar_passa_cerca", "jar_lad_tanque", "jar_plantado", "jar_terra_sobe", "jar_urubus", "jar_corpos", "jar_cobra",
	"ban_bracos", "ban_bandeira", "ban_cobra", "ban_janela_rosto", "ban_lad_banheira", "ban_mao_ralo", "ban_morcegos", "ban_lavada", "ban_parede_aranha", "ban_ponte", "ban_lad_teto", "sot_assoalho", "sot_cabeca_gaiola", "sot_caixa_rosto",
	"sot_corpos_malas", "sot_desce", "sot_dobrada", "sot_joelhos", "sot_morcegos", "sot_morta_velas", "sot_na_mala", "por_bracos_teto", "por_corpo_altar", "por_olho_poco", "por_olhos_potes", "por_raios", "por_rostos_pedra", "por_pesca",
	"por_aranha", "por_ponte", "sot_cadeira_alta", "sot_lad_sobe", "sot_tv", "sot_urubus", "sot_presente", "sot_corneta", "gua_embaixo", "gua_lad_van", "gua_lad_vidro", "gua_macaneta", "gua_mesa", "gua_pernas", "gua_silencio", "gua_teto",
	"gua_van", "coz_agachado", "gua_velha", "gua_procissao", "vo_encapuzados", "cor_ligacao", "por_guardados", "por_roda", "coz_cafe", "fre_ceia", "coz_jantar", "jar_rede", "ban_velhas", "sala_lav_sofa", "sala_benze", "sot_papai_noel",
	"por_inquilino", "davi_debaixo", "jar_desce", "frente_moca_pneu", "ban_corpo_em_pe", "ban_cocoras", "coz_lencol", "jar_poleiro", "por_velha_beira", "vo_sai_colchao", "por_corpo_sobe", "fre_lad_mureta", "fre_pescador", "coz_aranha",
	"vo_olavo_desce", "coz_gemeas", "vo_comprida", "vo_rosa_morta", "davi_mascaras", "coz_teto_mesa", "sala_buraco", "coz_ladrao_facas", "sala_moedas", "coz_tabuas", "gua_caixao", "davi_bracos_tapete", "gua_crianca", "sala_atras_sofa",
	"sala_relogio_dentro", "sot_folia", "davi_comprida", "cor_ajoelhada", "por_lavador_grande", "sala_sofa_senta", "ban_roupao", "ban_bruxa", "davi_corpo_cama", "frente_peixes", "sala_corpo_mesa", "sala_lav_caido", "sala_pilha", "vo_corpos",
	"cor_corpos", "ban_corpo_chao", "frente_respiro", "davi_coelhos"]      # presas à janela, à terra, à cama, à parede, ao móvel, ao buraco ou ao que carregam; ou no lugar de uma coisa que a cena tirou dali (o vigia, a porta fechada, a mesa, o espantalho, o lençol da poltrona, o manequim), que voltaria a aparecer atrás delas: não saem do lugar; ficam nítidas, de olho aceso, e o resto da imagem perde o foco
const INTEIRAS := ["frente_comprida", "frente_roda", "sala_pendente", "sala_jornal", "sala_boi", "coz_padeiro", "vo_mosquiteiro", "vo_costas_papel", "vo_pano_respira", "cor_teto", "cor_ponte", "cor_meninas", "cor_noiva", "davi_reza", "davi_montado",
	"por_sapo", "sala_chuva", "gua_guarda_chuva", "jar_guarda_chuva", "vo_cheira", "fre_muro_costas", "fre_colo", "jar_olavo_tabuas", "sala_danca", "vo_pendente", "vo_ponte", "frente_arvore", "ban_cracha", "vo_escala_cama", "jar_lad_galinheiro",
	"davi_noel", "cor_ladrao_teto", "por_cava", "cor_corre", "frente_quatro", "davi_cabana", "vo_levita", "fre_lad_fechadura", "sala_de_quatro", "coz_aponta", "davi_teto_quatro", "davi_folia", "davi_celia", "gua_tres", "vo_ladrao_reza",
	"ban_barba"]      # atrás de grade ou de vidro, de cabeça para baixo, debaixo do guarda-chuva ou sem corpo: torcido, viraria um retalho
const SO_PESCOCO := ["coz_pescoco", "coz_velha_pia", "davi_em_cima", "sala_armario_gente", "sala_ladrao_sofa", "sala_mulher_sofa", "sala_afunda", "sala_pescoco", "vo_ela_sentada", "vo_no_canto", "vo_vira_cadeira", "vo_voce_cama", "vo_coberta", "cor_aranha",
	"cor_lad_parede", "sot_lad_poltrona", "por_acordo", "fre_carregam", "fre_caixao", "frente_no_poste", "frente_banco_alguem", "jar_bananeira", "jar_mata", "jar_cresce", "jar_ela_casinha", "jar_voce", "jar_tanque_moca", "jar_cao_gente",
	"ban_corpo", "ban_davi", "ban_doze", "ban_gira", "ban_lad_vaso", "ban_penteia", "ban_vaso", "sot_bau", "sot_lavador", "sot_olavo_tampa", "por_olavo", "por_olavo_prega", "por_terno_poco", "por_velha_barril", "por_vulto", "sot_espelho",
	"sot_velha_berco", "gua_sentado", "ban_agachada", "por_no_canto", "ban_cortina", "ban_noiva", "ban_lavador_pia", "coz_embala", "gua_dois", "gua_atravessa", "gua_menino", "gua_atras"]      # meio escondidas por um móvel: saindo do lugar, apareceria o corte. O corpo fica onde está, e só a cabeça vira
const GIRO := [0.62, 0.95]                 # quanto o pescoço entorta (radianos): além do que um pescoço vivo vai


## Parado, e de repente avança um pedaço.
static func trancos(x: float, n: float) -> float:
	x = clampf(x, 0.0, 1.0) * n
	return (floorf(x) + smoothstep(0.60, 1.0, x - floorf(x))) / n


## O momento de quem percebeu: [quanto o pescoço já entortou, quanto do caminho até a lente já fez, quanto ainda aparece], tudo de 0 a 1.
static func momento(fase: int, u: float) -> Array:
	match fase:
		0:
			return [0.14 * smoothstep(0.45, 1.0, u), 0.0, 1.0]
		1:
			return [0.14 + 0.86 * trancos(u / 0.75, 3.0), 0.30 * trancos((u - 0.50) / 0.50, 2.0), 1.0]
		2:
			return [1.0, 0.30 + 0.48 * trancos(u, 5.0), 1.0]
	return [1.0, 0.78 + 0.22 * smoothstep(0.0, 0.07, u), 1.0 - smoothstep(0.045, 0.085, u)]      # some do cômodo no mesmo instante em que o rosto chega ao vidro


## Quem se mexe entre os que estão na imagem: o que está percebendo você agora; sem nenhum, o que já chegou mais perto. −1: ninguém.
static func qual(anoms: Array) -> int:
	var melhor := -1
	var nota := 0.0
	for i in anoms.size():
		var q: Array = anoms[i].get("encara", [])
		if q.is_empty():
			continue
		var n: float = float(q[0]) + float(q[1]) * 0.5 + (4.0 if anoms[i].get("eu", false) else 0.0)
		if n > nota:
			nota = n
			melhor = i
	return melhor


## Tudo o que o shader precisa, ou vazio se ela ainda não se mexeu. sem = o que faz cada um entortar para um lado; ir = câmera no infravermelho.
static func pose(placa: Placas, g: Dictionary, fase: int, u: float, t: float, sem: int, ir := false, id := "") -> Dictionary:
	var m := momento(fase, u)
	if m[0] < 0.004 and m[1] < 0.004:
		return {}
	if g.is_empty():                                                 # uma sombra, um reflexo, um cabelo no teto: não tem corpo para mexer; fica nítido, e o resto da imagem perde o foco
		return {"vai_h": Vector4.ZERO, "vai_f": Vector4.ZERO, "vai_s": Vector4(4.0, 1.0, 1.0, 1.0), "vai_p": Vector4.ZERO, "vai_o": Vector4(-9, -9, -9, -9), "vai_b": Vector4(0.0, 0.0, 0.0, 1.0)}
	var acaso := float(posmod(sem * 37 + 11, 101)) / 100.0
	var lado := 1.0 if posmod(sem, 2) == 0 else -1.0
	var h0 := Vector2(g.cab[0], g.cab[1])
	var f0 := Vector2(g.fim[0], g.fim[1])
	var ol: Array = g.get("olhos", [])
	var o := Vector4(ol[0][0], ol[0][1] * ASP, ol[-1][0], ol[-1][1] * ASP) if not ol.is_empty() else Vector4(-9, -9, -9, -9)
	var aceso := 0.0 if ol.is_empty() else maxf(0.45 * smoothstep(0.1, 0.8, m[0]), smoothstep(0.25, 0.9, m[1])) * (0.9 if ir else 0.35)
	if id in PARADAS:                                                # 2 = é ela mesma, no lugar em que está: não a apague dali (3 = e todas as outras com ela)
		return {"vai_h": Vector4(h0.x, h0.y * ASP, h0.x, h0.y * ASP), "vai_f": Vector4(f0.x, f0.y * ASP, f0.x, f0.y * ASP), "vai_s": Vector4(3.0 if g.has("t") else 2.0, 1.0, 1.0, 1.0),
			"vai_p": Vector4.ZERO, "vai_o": o, "vai_b": Vector4(aceso, float(g.cab[2]) * 0.10, 0.0, 1.0)}
	var c := Vector3(g.c3[0], g.c3[1], g.c3[2])
	var cam := Vector3(placa.cab.cam.pos[0], placa.cab.cam.pos[1], placa.cab.cam.pos[2])
	var fica: bool = id in SO_PESCOCO
	var ida := Vector3.ZERO if fica else Vector3(cam.x - c.x, cam.y - c.y, 0.0) * float(g.get("ate", 0.0)) * smoothstep(0.0, 0.78, m[1])      # vem pelo chão, se houver chão
	var z0 := placa.longe([c.x, c.y, c.z])
	var z1 := placa.longe([c.x + ida.x, c.y + ida.y, c.z])
	if z0 / maxf(z1, 0.05) > MAIOR:                                # até aqui, e não mais
		ida *= (z0 - z0 / MAIOR) / maxf(z0 - z1, 0.001)
		z1 = z0 / MAIOR
	var anda := smoothstep(0.02, 0.30, ida.length())
	var cresce := maxf(z0 / maxf(z1, 0.05), 1.0)                     # a cabeça e os pés crescem o mesmo tanto: é a perspectiva, e não um esticão
	var pes := cresce
	var h1 := h0 + placa.na_tela([c.x + ida.x, c.y + ida.y, c.z]) - placa.na_tela([c.x, c.y, c.z])
	var f1 := f0
	if anda > 0.0:
		f1 = f0 + placa.na_tela([g.pe[0] + ida.x, g.pe[1] + ida.y, g.pe[2]]) - placa.na_tela([g.pe[0], g.pe[1], g.pe[2]])
	var corpo := ((h0 - f0) * Vector2(1.0, ASP)).length()
	if not fica:
		h1 += ((Vector2(0.5, 0.42) - h1).normalized() * corpo * (0.07 * m[0] + 0.09 * smoothstep(0.2, 0.78, m[1]) * (1.0 - anda))) / Vector2(1.0, ASP)      # se inclina para o meio da imagem
	var treme := 0.05 * sin(t * 31.0) * smoothstep(0.80, 0.95, sin(t * 1.9 + acaso * 6.0)) if fase >= 1 else 0.0      # um espasmo curto, de vez em quando
	var giro: float = lado * lerpf(GIRO[0], GIRO[1], acaso) * float(m[0]) + treme
	var k := Vector2(1.0, ASP)
	var pesc := Vector2(g.pesc[0], g.pesc[1]) if g.has("pesc") else Vector2.ZERO
	var tam := ((h0 - pesc) * k).length() if g.has("pesc") else 0.0
	if not fica and (((h0 - f0) * k).length() < SO_CABECA or id in INTEIRAS):                          # sem tronco não há o que entortar: cresce inteira, inclinando devagar
		f0 = h0 + Vector2(0.0, 0.08) / k
		f1 = h1 + Vector2(0.0, 0.08 * cresce).rotated(giro * (0.18 if id in INTEIRAS else 0.45)) / k      # um corpo inteiro inclina pouco: muito, ele sairia do chão
		pes = cresce
		giro = 0.0
		tam = 0.0
	return {"vai_h": Vector4(h0.x, h0.y * ASP, h1.x, h1.y * ASP), "vai_f": Vector4(f0.x, f0.y * ASP, f1.x, f1.y * ASP), "vai_s": Vector4(1.25 if fica else 1.0, cresce, pes, m[2]),
		"vai_p": Vector4(pesc.x, pesc.y * ASP, tam, giro), "vai_o": o,
		"vai_b": Vector4(aceso, float(g.cab[2]) * 0.10, 0.42 * anda, clampf(sqrt(cresce), 1.0, 1.5) if ir else 1.0)}


## O mesmo caminho para quem só a câmera fantasma mostra: não pisa no chão, então vem inteira. r = retângulo na imagem, dist = a que distância está.
## Devolve [retângulo, distância, giro da cabeça, quanto aparece].
static func paira(r: Array, dist: float, fase: int, u: float, t: float, sem: int) -> Array:
	var m := momento(fase, u)
	var s := 1.0 + (PAIRA - 1.0) * smoothstep(0.0, 0.9, m[1])
	var pe := Vector2((r[0] + r[2]) * 0.5, r[3])
	var p1 := pe + Vector2((0.5 - pe.x) * 0.16, 0.03) * (s - 1.0) / (PAIRA - 1.0)      # os pés descem um pouco: chegou mais perto, no mesmo chão
	var acaso := float(posmod(sem * 37 + 11, 101)) / 100.0
	var treme := 0.05 * sin(t * 31.0) * smoothstep(0.80, 0.95, sin(t * 1.9 + acaso * 6.0)) if fase >= 1 else 0.0
	return [[p1.x + (r[0] - pe.x) * s, p1.y + (r[1] - pe.y) * s, p1.x + (r[2] - pe.x) * s, p1.y + (r[3] - pe.y) * s], dist / s,
		(1.0 if posmod(sem, 2) == 0 else -1.0) * lerpf(GIRO[0], GIRO[1], acaso) * float(m[0]) * 0.9 + treme, m[2]]
