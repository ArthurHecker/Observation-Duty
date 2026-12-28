class_name EventosJogo
extends RefCounted
## O que a tela, o som e a vibração fazem quando a noite avisa alguma coisa. A regra mora na simulação; aqui é só reação.

var j                                       # tela_jogo
var _tel := 0.0
var _int := 0.0
var _voz := ""
var _falou := {}
var _tut := false                          # a primeira noite está ensinando
var _tut_t := 0.0
var _tut_c := ""                           # em que cômodo está o que ela manda achar
var _cao := 24.0                           # segundos até o cachorro da rua começar a latir
var _late := 0.0                           # e por quanto tempo ainda late
var _fareja := true                        # desta vez ele late logo antes de alguma coisa mudar
var _pego := false
var _bate := 0.0                           # segundos até ela bater de novo no vidro
const LEMBRA := ["_tel", "_int", "_falou", "_tut", "_tut_t", "_tut_c", "_cao", "_late", "_fareja", "_pego", "_bate"]      # o que vai junto com o turno guardado


func lembra() -> Dictionary:
	var d := {}
	for k in LEMBRA:
		d[k] = get(k)
	return d


func _init(tela) -> void:
	j = tela


func _uma(id: String) -> void:
	if not _falou.has(id):
		_falou[id] = true
		Sfx.fala(id)


func trata(e: Dictionary) -> void:
	var s: NightSim = j.sim
	match e.e:
		"nasceu":
			if not e.falsa:
				_cao_cala()
				if s.efe.tem("ouve") and not s.guarita.radio and s.ativas.any(func(a): return a.id == e.id and a.conta) and not j.vendo(e.comodo):      # ouvido de vigia: com o rádio desligado, dá para ouvir
					Sfx.toca("madeira_range", 0.22, 0.9 + randf() * 0.2, [-0.6, 0.6].pick_random())
					Sfx.legenda.emit(tr_("J_OUVIU"), 2.6, "som")
			if e.id == NightSim.FORA:
				if j.vendo(e.comodo) or (s.lado == "monitor" and s.camera == e.comodo):
					Sfx.toca("chiado", 0.5)
					Sfx.legenda_som("S_CAM_FORA")
			elif e.ao_vivo and not s.db.por_id[e.id].vivo:
				Sfx.toca("troca_cam", 0.35)                       # o engasgo da fita que cobre a troca
			if e.id == "vo_ela_em_pe" or e.id == "vo_1979":
				Sfx.toca("tensao_baixa", 0.45)
			elif e.id == "coz_gavetas" and j.cena_mic() and s.lado == "monitor" and s.camera == e.comodo and not e.falsa:
				Sfx.toca("gaveta", 0.55)
				Sfx.legenda_som("S_GAVETA")
		"ela_perto":
			_perto(int(e.de), int(e.para))
		"lavadores_saem":
			Sfx.toca("porta_van", 0.9 if j.vendo("frente") else 0.28)
			Sfx.legenda_som("S_VAN")
		"lavadores_chegam":
			Sfx.toca("radio_bip", 0.5)
		"laudo":
			_laudo(e)
		"hora_morta":
			Sfx.toca("hora_morta", 0.45)                                # as telas vão escurecendo, e o som vai junto: nada estoura
			Sfx.para_lacos(1.8)
			if e.fala != "":
				j.depois(float(e.dura) + 1.2, func(): Sfx.fala(e.fala))
		"hora_morta_fim":
			Sfx.toca("troca_cam", 0.3)
		"recado":
			Sfx.toca("secretaria", 0.8)
			j.avisos.poe(tr_("TEL_CELIA"), "central", 3.0)
			j.depois(1.6, func(): Sfx.fala(e.fala))
		"fala":
			Sfx.toca("radio_bip", 0.45)
			j.depois(0.5, func(): Sfx.fala(e.fala))
		"sonho":
			j.sonha()
		"folha":
			Sfx.toca("radio_bip", 0.45)
			j.depois(0.5, func(): Sfx.fala(e.fala))
			Profile.junta("gente", "LAVADORES_TRES")
		"libera":
			Sfx.toca("ferramenta", 0.8)
			j.avisos.poe(tr_("J_FERRAMENTA") % tr_("F_" + String(e.ferramenta).to_upper()), "novo", 5.0)
			j.monta_ferramentas()
			if e.ferramenta == "fant":
				j.depois(9.0, func(): j.dica("T_FANT"))
			elif e.ferramenta == "caixa":
				j.depois(12.0, func(): j.dica("T_CAIXA"))
			elif e.ferramenta == "term":
				j.depois(14.0, func(): j.dica("T_TERM"))
		"caiu":                                                        # um dos nossos passou por uma assombração
			Sfx.toca("desmaia", 0.65 if e.comodo == j.sim.camera and not j.gua.visible else 0.35)
			Settings.vibra(90)
			j.avisos.poe(tr_("J_CAIU") % tr_("COMODO_" + e.comodo), "vermelho", 5.5)
			j._quando_calar(1.6, func(): _uma("ADEMAR_CAIU"))
		"levantou":
			Sfx.toca("radio_bip", 0.5)
			j.avisos.poe(tr_("J_LEVANTOU"), "novo", 4.0)
		"desistiu":
			Sfx.toca("radio_clique", 0.6)
			j.avisos.poe(tr_("J_DESISTIU"), "vermelho", 5.0)
			j._quando_calar(2.0, func(): Sfx.fala("ADEMAR_DESISTE"))
		"vulto":                                                       # alguém atravessa a casa correndo
			Sfx.toca("correm", 0.45 if j.gua.visible else 0.6)
			Sfx.legenda_som("S_CORRE_CASA", 2.4)
			j.depois(4.5, func():
				j.dica("T_VULTO")
				_uma("ADEMAR_VULTO"))
		"escuta":                                                      # alguém que morreu na casa disse uma frase inteira
			Sfx.corta("v_esc_")
			Sfx.toca("v_" + String(e.id).to_lower(), 1.0)
			Sfx.legenda.emit(tr_(e.id), 4.6, "voz")
			if Profile.junta("vozes", e.id):
				j.depois(4.0, func(): j.avisos.poe(tr_("J_VOZ_NOVA"), "novo", 3.0))
		"escuta_lugar":                                                # o nome de um cômodo: tem coisa errada lá
			Sfx.toca("v_esc_l_" + String(e.c), 1.0)
			Sfx.legenda.emit(tr_("ESC_LUGAR") % tr_("COMODO_" + String(e.c)).to_lower(), 3.4, "voz")
		"escuta_nada":
			Sfx.toca("caixa_voz_%d" % int(e.i), 0.8)
			if not _falou.has("caixa_nada"):
				_falou["caixa_nada"] = true
				Sfx.legenda_som("S_CAIXA_NADA", 2.4)
		"escutam":                                                     # escutou demais
			Sfx.corta("v_esc_")
			Sfx.toca("v_esc_treze_%d" % int(e.i), 1.0)
			Sfx.legenda.emit(tr_("ESC_TREZE_%d" % int(e.i)), 4.4, "voz")
			Settings.vibra(300)
			j.depois(3.6, func(): j.avisos.poe(tr_("J_ESCUTAM"), "vermelho", 4.0))
		"casa_mexe":                                                   # quem entrou não era gente
			Sfx.toca("casa_acorda" if int(e.i) == 0 else "madeira_range", 0.9 if int(e.i) == 0 else 0.6)
			if int(e.i) == 0:
				j.avisos.poe(tr_("J_CASA_MEXE"), "vermelho", 4.0)
				Sfx.legenda_som("S_CASA_GEME")
				Settings.vibra(200)
		"voz":
			_voz = e.voz
			Sfx.laco("musica_radio", 0.0, 0.8)
			Sfx.laco("chiado_radio", 0.5, 0.5)
			Sfx.toca("v_radio_" + _voz.to_lower(), 1.0)
			Sfx.legenda.emit(tr_("RADIO_" + _voz), float(e.dura) * 0.8, "voz")
		"voz_acaba":
			_voz = ""
			Sfx.corta("v_radio_")
			Sfx.laco("chiado_radio", 0.0, 0.3)
		"radio":
			Sfx.toca("radio_clique", 0.8)
			if e.get("sozinho", false) and not e.on:
				Sfx.legenda_som("S_RADIO_CALA")
		"telefone":
			_tel = 0.0
		"telefone_para":
			Sfx.toca("telefone_fim", 0.5)
		"atendeu":
			Sfx.toca("telefone_gancho", 0.8)
			if e.falso:
				Sfx.toca("respiracao", 0.55, 1.0, 0.0, 1.2)
				Sfx.legenda.emit(tr_("TEL_MUDO"), 5.0, "voz")
		"interfone":
			_int = 0.0
			if j.sim.noite == 1:                                          # o primeiro ensina; depois basta o botão Guarita piscando
				j.dica("V_TOCA")
		"interfone_aberto":
			j._dica_some("V_TOCA")
			Sfx.toca("interfone_clique", 0.8)
			Sfx.toca("v_" + String(e.visita), 1.0, 1.0, 0.0, 0.25)
		"resposta":
			Sfx.toca("v_%s_%s" % [e.visita, String(e.pergunta).to_lower()], 1.0, 1.0, 0.0, 0.2)
			if e.visita == "cracha_azul" and e.pergunta == "ADEMAR":      # ele diz que é o Ademar; o Ademar fala no rádio
				j.depois(2.2, func(): _uma("ADEMAR_RADIO"))
		"encara":
			_encara(e)
		"onda":                                                       # a casa inteira se mexe de uma vez
			Sfx.toca("casa_acorda", 0.24)
			Sfx.legenda_som("S_CASA_GEME")
		"visita_fim":
			_visita(e)
		"queda":
			Sfx.para_lacos(0.8)
			Sfx.toca("luz_cai", 0.5)
			Sfx.legenda_som("S_LUZ")
			j.fecha_tudo()
			j.depois(5.4, func():                                   # só depois da primeira batida: antes dela, silêncio
				if s.guarita.queda:
					Sfx.fala("ADEMAR_LUZ"))
		"disjuntor":
			Sfx.toca("disjuntor_ok" if e.ok else "disjuntor_erro", 0.9)
			Settings.vibra(25 if e.ok else 160)
		"luz_volta":
			Sfx.toca("energia_volta", 0.9)
			j.gua.camada("rosto", 0.0)
			j.gua.quadro.visible = false
		"batida":
			_batida(e.forca)
		"rosto_vidro":
			j.gua.camada("rosto", 1.0)
			Sfx.toca("tensao_baixa", 0.6)
		"guarita_estranha":
			Settings.vibra(80)                                      # sem som nenhum: o da guarita some enquanto há alguém na sua cadeira
			if e.qual == "outro" and s.noite == 3:
				j.depois(4.0, func(): _uma("ADEMAR_PORTA"))
		"virou_errado":                                               # ela está ali, do outro lado do vidro. Sem susto: só está
			Sfx.para_lacos(1.2)
			Sfx.toca("tensao_baixa", 0.5)
			Sfx.legenda_som("S_RESP_PERTO")
		"bandidos":
			_bandidos(e)
		"policia_chamada":
			j.pin.saiu(e.comodo, e.p, true)
			Sfx.toca("radio_bip", 0.6)
		"policia":
			for i in e.get("ids", []):
				_ficha(i)
			j.pin.policia(e.certo)
			Sfx.toca("sirene", 0.8 if e.certo else 0.4)
			Sfx.legenda_som("S_SIRENE")
			_tira_laudo()
		"chamado":
			if e.get("outro", false):                                 # não foi você quem chamou
				Sfx.toca("radio_bip", 0.7)
				j.avisos.poe(tr_("J_OUTRO_CHAMOU") % tr_("COMODO_" + e.comodo), "vermelho", 4.5)
				return
			j.pin.saiu(e.comodo, e.p)
			Sfx.toca("radio_bip", 0.7)
			Settings.vibra(40)
		"recusado":
			Sfx.toca("erro", 0.7)
			j.avisos.poe(tr_({"ocupada": "R_OCUPADA", "fila": "R_CHEIA", "repetido": "R_IGUAL", "policia": "R_IGUAL"}[e.motivo]), "central", 2.6)
		"efeito":                                                     # quem você deixou entrar mudou alguma coisa: primeiro ele termina de falar
			j.depois(3.4, func():
				Sfx.toca("radio_bip" if e.bom else "tensao_baixa", 0.5)
				j.avisos.poe(tr_("EFE_" + String(e.id)), "novo" if e.bom else "vermelho", 7.0))
		"efeito_fim":
			if tr_("CURTO_" + String(e.id)) != "CURTO_" + String(e.id):
				j.avisos.poe(tr_("J_PASSOU") % tr_("CURTO_" + String(e.id)), "central", 3.0)
		"fila_cancelada":
			if int(e.foram) > 0:
				j.depois(5.0, func(): j.avisos.poe(tr_("J_FILA_PERDIDA"), "vermelho", 3.5))
		"poder":
			_poder(e)
		"sopro":
			var cam := int(s.db.comodos[e.comodo].cam) if e.comodo != "" else 0
			if e.de == "doze":                                        # pelo rádio, baixinho
				Sfx.toca("chiado", 0.18)
				Sfx.toca("v_sopro_%d" % cam, 0.9)
				Sfx.legenda.emit(tr_("J_SOPRO_doze") % cam, 4.0, "voz")
			else:
				Sfx.toca("radio_bip", 0.5)
				j.avisos.poe(tr_("J_SOPRO_carteiro") % cam if cam > 0 else tr_("J_SOPRO_NADA"), "novo", 5.0)
		"regra":
			_regra(e)
		"evidencia":
			Profile.junta("evidencias", e.id)
			j.registrou(e.id)
		"alcapao_abre":
			Sfx.toca("madeira_range", 0.55)
		"trava_relogio":
			Sfx.para_lacos(1.5)
			Sfx.toca("relogio_para", 0.45)
		"destrava_relogio":
			Sfx.toca("sino", 0.6)
		"casa_acorda":
			Sfx.toca("casa_acorda", 0.5)
		"ela_sai":
			Sfx.toca("tensao_baixa", 0.5)
		"ela_andou":
			Sfx.toca("passo_molhado", 0.5 if e.comodo in ["frente", "sala"] else 0.35)
			if j.vendo(e.comodo):
				Sfx.toca("troca_cam", 0.35)
			if e.comodo == "frente":
				Sfx.legenda_som("S_PASSOS")
		"ela_no_vidro":
			_batida(0.6)
		"som":                                                        # em volta da guarita: não há nada para reportar, só para ouvir
			Sfx.toca(e.som, float(e.forca) * (0.4 if j.cena_mic() else 1.0), 1.0, [-0.8, 0.8].pick_random())
			Sfx.legenda_som(e.legenda)
		"lampada":
			Sfx.toca("lampada", 0.5, 0.8)
			j.apaga_lampada(float(e.dura))
		"chuvisco":
			Sfx.toca("chiado", 0.3)
			j.chuvisca(float(e.dura))
		"troca_sozinha":
			Sfx.toca("troca_cam", 0.3)
			j.trocou_sozinha()
		"fant_acabou":
			Sfx.toca("ferramenta", 0.5, 0.7)
			j.sem_bateria()
		"escolha":
			Sfx.para_lacos(1.5)
			Sfx.toca("sol_nasce", 0.9)
			j.escolha()
		"tutorial":
			_tut = true
			_tut_t = 0.0
			_tut_c = e.get("comodo", _tut_c)
			_tutorial(e.passo)
		"fim":
			j.acaba(e.como)


static func tr_(k: String) -> String:
	return TranslationServer.translate(k)


## O que entra no Arquivo. O plantão curto não assina nada: dele não fica ficha.
func _ficha(i: String) -> void:
	if j.sim.cobertura == 0:
		Profile.junta("fichas", i)


func _poder(e: Dictionary) -> void:
	match e.id:
		"varredura":
			Sfx.toca("ferramenta", 0.7, 1.2)
			j.avisos.poe(tr_("PD_LIMPA" if e.onde.is_empty() else "PD_USOU_varredura"), "novo", 5.0)
		"sirene":
			Sfx.toca("sirene", 0.4)
			Sfx.legenda_som("S_SIRENE")
			j.avisos.poe(tr_("PD_USOU_sirene"), "novo", 4.0)
		"folego":                                                     # a casa para, e o som para com ela
			Sfx.toca("hora_morta", 0.4)
			j.silencio(18.0)
			j.avisos.poe(tr_("PD_USOU_folego"), "novo", 4.0)
		"tranca":
			Sfx.toca("casa_acorda", 0.6)
			Settings.vibra(220)
			j.avisos.poe(tr_("PD_USOU_tranca"), "novo", 7.0)


## Uma regra de hoje foi quebrada, ou cumprida.
func _regra(e: Dictionary) -> void:
	match e.como:
		"quebrou":
			Sfx.toca("tensao_baixa", 0.6)
			Settings.vibra(140)
			j.regra_quebrou()
			j.avisos.poe("%s %s" % [Bilhete.frase({"id": e.id, "v": e.v}, j.sim.db, true) + ".", tr_("RN_QUEBROU")], "vermelho", 5.5)
		"perdoada":
			Sfx.toca("papel", 0.7)
			j.regra_quebrou()
			j.avisos.poe(tr_("RN_PERDOADA"), "novo", 5.5)
		"cumpriu":
			Sfx.toca("radio_bip", 0.6)
			j.avisos.poe(tr_("RN_CUMPRIU"), "novo", 4.5)
		"hora":
			Sfx.toca("radio_bip", 0.4)
			j.avisos.poe(tr_("RN_HORA"), "novo", 4.0)


## Quem você está olhando percebeu. A primeira vez de cada coisa vem com um aviso; o resto é som, cada vez mais perto.
func _encara(e: Dictionary) -> void:
	if e.gente:                                                    # um ladrão que viu a câmera
		if int(e.fase) == Encara.PERTO:
			Sfx.toca("madeira_range", 0.5)
		return
	match int(e.fase):
		Encara.MEXE:
			Sfx.toca("tensao_baixa", 0.45)
			_uma("ADEMAR_OLHO" if e.id == "ela_anda" or String(e.id).begins_with("ela_") else "ADEMAR_ENCARA")
			if not Profile.tem("dias", "encara"):
				Profile.junta("dias", "encara")
				j.dica("T_ENCARA")
		Encara.PERTO:
			Sfx.toca("passo_molhado", 0.5)
			Sfx.legenda_som("S_CHEGA_PERTO")
			Settings.vibra(60)
		Encara.LENTE:
			Sfx.toca("respiracao_perto", 0.78)
			Sfx.legenda_som("S_RESP_PERTO")
			Settings.vibra(140)
			_uma("ADEMAR_ENCARA_2")


func _laudo(e: Dictionary) -> void:
	j.pin.voltou(e.comodo, e.pontos)
	for i in e.ids:
		_ficha(i)
	if e.certo:
		Sfx.toca("impressora", 0.6)
		if _tut and j.sim.tutorial == 0:
			_tut = false
			j.depois(1.6, func(): _uma("TUT_7"))
		if e.ids.has("lav_quarto"):
			Sfx.toca("tensao_baixa", 0.5)
	else:
		Sfx.toca("erro", 0.45)
		if e.linha.begins_with("LAUDO_NADA"):
			_uma("ADEMAR_ERRO")
		elif e.linha == "LAUDO_E_GENTE":
			_uma("ADEMAR_GENTE")
	_tira_laudo()


func _tira_laudo() -> void:
	var l: Dictionary = j.sim.laudos[-1]
	j.avisos.poe(linha_do_laudo(l, j.sim.noite == 1 and j.sim.t < j.sim.hora_s("03:00")), "papel", 5.5, "%s  %s" % [Letreiro.so_hora(l.hora), tr_("COMODO_" + l.comodo)])


## O que eles escreveram.
## "seco" (Noite 1, até as 3h): só a primeira frase, o que foi feito. O resto entrega a casa, e fica para o laudo da manhã.
static func linha_do_laudo(l: Dictionary, seco := false) -> String:
	var id: String = l.linha.trim_prefix("LAUDO_")
	var t := tr_(l.linha)
	if seco and (id == id.to_lower() or id.begins_with("NADA_")):      # os outros avisos ensinam a jogar: saem inteiros
		t = t.get_slice(". ", 0).trim_suffix(".") + "."
	return t


func _batida(forca: float) -> void:
	Sfx.toca("batida_vidro", 0.25 + 0.4 * forca, 0.92 + 0.16 * randf())
	Settings.vibra(int(20 + 60 * forca))
	Sfx.legenda_som("S_BATIDA")


## Um passo dela. Só a janela mostra; de costas, você ouve.
func _perto(de: int, para: int) -> void:
	j.gua.ela_andou()
	if para > de:
		match para:
			3: _uma("ADEMAR_SENSOR")
			4:
				Sfx.toca("passo_molhado", 0.35)
				Sfx.legenda_som("S_MOLHADO")
				_uma("ADEMAR_PORTA")
			Cerco.VIDRO:
				_bate = 2.0
				Sfx.toca("macaneta", 0.5)
				Settings.vibra(60)
				Sfx.legenda_som("S_MACANETA")
				if j.sim.lado != "janela":                        # quem joga sem som também precisa saber que o tempo está correndo
					j.avisos.poe(tr_("J_BATENDO"), "central", 3.5)
	j.gua.camada("macaneta", 1.0 if para == Cerco.VIDRO else 0.0)


func _visita(e: Dictionary) -> void:
	j.gua.interfone.fecha()
	Sfx.corta("v_" + String(e.visita))
	var k := "V_IGNOROU" if e.decisao == "ignorar" else "V_%s_%s" % [e.visita, "ABRIU" if e.abriu else "NAO"]
	Sfx.legenda.emit(tr_(k), 5.0, "voz")
	Sfx.toca(k.to_lower(), 1.0, 1.0, 0.0, 0.2)
	if e.abriu:
		Sfx.toca("portao", 0.8)
		if not e.gente:
			var som: String = {"davi_voz": "passos_criancas", "moca": "passo_molhado", "celia_porta": "porta_casa"}.get(String(e.visita), "relance")
			j.depois(2.5, func(): Sfx.toca(som, 0.8))
	for i in int(e.batidas):
		j.depois(3.0 + i * 0.7, func(): _batida(0.5))
	if String(e.fala) != "":
		j.depois(6.0, func(): Sfx.fala(e.fala))
	if e.visita == "nelson_2":
		var sim: NightSim = j.sim
		Profile.junta("gente", sim.arquivo[-1])
		if e.abriu:
			j.depois(6.5, func():
				j.reza = true
				Sfx.legenda_som("S_REZA", 3.0))


func _bandidos(e: Dictionary) -> void:
	match e.fase:
		"muro":
			Sfx.toca("cachorro", 0.5)
			Sfx.legenda_som("S_CACHORRO")
		"dentro":
			Sfx.toca("porta_arromba" if int(e.i) == 1 else "madeira_range", 0.6 if int(e.i) == 1 else 0.4)
			Settings.vibra(40)
		"medo":                                                       # ele ouviu alguém atrás dele
			Sfx.toca("tensao_baixa", 0.35)
		"sirene":
			Sfx.toca("sirene", 0.25)
			Sfx.toca("correm", 0.6)
		"casa":
			Sfx.toca("grito_longe", 0.30)
			if e.get("arrasta", false):                               # um deles fugiu: bate no seu vidro, baixo, pedindo para entrar. Nada pula na tela
				j.depois(7.0, func():
					j.gua.camada("bandido", 1.0)
					Sfx.fala("BANDIDO"))
				j.depois(8.2, func(): _batida(0.15))
				j.depois(9.6, func(): _batida(0.25))
				j.depois(11.2, func(): _batida(0.3))
		"corpo":
			Sfx.toca("tensao_baixa", 0.5)
		"fim":
			if e.get("arrasta", false):
				j.gua.leva("bandido")
				Sfx.toca("arrasta", 0.5)
		"fogem":
			Sfx.toca("correm", 0.7)


func _tutorial(p: int) -> void:
	match p:
		2:
			Sfx.fala("TUT_2")
			if j.sim.t_cam == 0.0:
				j.dica("T_CAMERAS" if j.toque_na_tela() else "T_CAMERAS_PC")
		3:
			Sfx.fala("TUT_6")
			j.dica("T_GUARITA" if j.toque_na_tela() else "T_GUARITA_PC")
		4:
			j.dica("T_SOZINHO")


## O que o Ademar comenta quando você chega nas coisas.
func _ensina(dt: float) -> void:
	var s: NightSim = j.sim
	if not _falou.has("janela") and s.tutorial == 0 and s.cerco.passo >= 2 and s.lado == "monitor" and not j._tem_painel() and not Profile.tem("dias", "janela") and (s.noite > 1 or s.pesadelo or s.t >= s.hora_s("03:00")):      # na primeira noite, até as três, podia ser alguém na rua
		_falou["janela"] = true                                       # a primeira vez que ela se aproxima, e na noite seguinte a uma derrota: onde se vê
		Profile.junta("dias", "janela")
		Sfx.fala("ADEMAR_JANELA")
		j.dica("T_JANELA")
	if j.cena.fant and j.cena.viu_fant != "" and not _falou.has("fant_2") and not Profile.tem("dias", "fant_2"):
		_falou["fant_2"] = true                                       # o primeiro fantasma que você vê
		Profile.junta("dias", "fant_2")
		j.dica("T_FANT_2")
	if s.lado == "monitor" and s.ferramentas.has("term") and not s.ligadas.get("term", false) and not Profile.tem("dias", "frio") and s.t - s.t_cam > 2.0 and not s.fora_do_ar(s.camera) and s.camera != "vo" and Termico.ambiente(s, s.camera) < float(Termico.COMODO[s.camera]) - 6.0:
		Profile.junta("dias", "frio")                                 # a primeira vez que o número cai na frente de quem está olhando
		j.dica("T_FRIO")
	if s.lado == "monitor" and not Profile.tem("dias", "telinha") and s.ativas.any(func(a): return a.falsa and a.comodo == s.camera and s.t - a.nasceu > 3.0):
		Profile.junta("dias", "telinha")                              # a primeira vez que a sua cabeça inventa: a telinha não mente
		_uma("ADEMAR_TELINHA")
		j.dica("T_TELINHA")
	if s.lado == "monitor" and s.fora_do_ar(s.camera) and not Profile.tem("dias", "fora"):
		Profile.junta("dias", "fora")                                 # a primeira câmera que cai: ninguém avisou que era para reportar
		j.dica("T_FORA")
	if s.roteiro.band.get("fase", "") == "muro" and s.vendo("frente") and s.t - maxf(s.t_cam, float(s.roteiro.band.t0)) > 5.0 and s.policia_em == INF and not Profile.tem("dias", "gente"):
		Profile.junta("dias", "gente")                                # os primeiros bandidos que você encontra na câmera
		_uma("ADEMAR_GENTE")
	if s.tutorial == 1 and s.t > 4.0 and s.t_cam == 0.0 and not _falou.has("cameras"):
		_falou["cameras"] = true
		j.dica("T_CAMERAS" if j.toque_na_tela() else "T_CAMERAS_PC")
	if not _falou.has("decora") and s.t > 5.0 and s.t < 20.0 and (s.tutorial == 0 or s.t_cam > 0.0) and s.vendo(s.camera) and not j._tem_painel() and not Profile.tem("dias", "decora%d" % s.noite):
		_falou["decora"] = true
		Profile.junta("dias", "decora%d" % s.noite)
		j.dica("T_DECORA" if s.noite == 1 else "T_DECORA_2")
	if s.noite != 1 or s.pesadelo:
		return
	if s.tutorial > 0 and Sfx.falando == "" and s.vendo("frente") and s.t > 4.0:
		_uma("TUT_1")
	if s.tutorial == 2:
		_tut_t += dt
		if s.vendo(_tut_c) and _tut_t > 3.0 and not _falou.has("achou"):
			_falou["achou"] = true
			j.dica("T_ACHOU" if j.toque_na_tela() else "T_ACHOU_PC")
		if _tut_t > 32.0 and not s.lavadores.vem(_tut_c, true) and not _falou.has("TUT_3"):
			_uma("TUT_3")
			j.dica("T_ONDE", int(s.db.comodos.get(_tut_c, {}).get("cam", 2)))
	if _tut and s.lado == "monitor" and s.lavadores.limpando(s.camera):
		_uma("TUT_5")
	if not _falou.has("zoom") and s.lado == "monitor" and not Profile.tem("evidencias", "E2") and s.camera == "sala" and s.evidencia_aqui("E2"):
		_falou["zoom"] = true
		j.dica("T_ZOOM" if j.toque_na_tela() else "T_ZOOM_PC")


## Toques que se repetem enquanto a coisa dura.
func passo(dt: float) -> void:
	var g: Guarita = j.sim.guarita
	_ensina(dt)
	_cachorro(dt)
	var b: Dictionary = j.sim.roteiro.band
	if b.get("fase", "") != "casa" or not b.ev.get("arrasta", false):
		_pego = false
	elif not _pego and not b.has("corpo") and j.vendo("corredor") and absf(j.sim.t - b.casa_em - 5.3) > 3.3:      # no silêncio, não
		_pego = true                                              # só se ouve: o Corredor está no escuro
		Sfx.toca("arrasta", 0.35)
		Sfx.legenda_som("S_ARRASTA")
	if j.sim.cerco.passo == Cerco.VIDRO:                             # no vidro: batidas cada vez mais juntas, nunca um estouro
		_bate -= dt
		if _bate <= 0.0:
			var k: float = clampf(j.sim.cerco.tempo / j.sim.cerco.limite, 0.0, 1.0)
			_bate = lerpf(6.5, 1.8, k)
			_batida(lerpf(0.2, 0.7, k))
	if not g.toque.is_empty():
		_tel -= dt
		if _tel <= 0.0:
			_tel = 3.0
			Sfx.toca("telefone_toque", 0.35 if j.cena_mic() else 0.8)
			Settings.vibra(180)
			Sfx.legenda_som("S_TELEFONE")
	if not g.visita.is_empty() and not g.visita.aberto:
		_int -= dt
		if _int <= 0.0:
			_int = 3.4
			Sfx.toca("interfone_toque", 0.35 if j.cena_mic() else 0.8)
			Sfx.legenda_som("S_INTERFONE")


## Um cachorro late longe, na rua, e se cala no instante em que alguma coisa muda na casa. Metade das vezes ele começa pouco antes:
## quem joga com o som aprende a desconfiar do silêncio.
func _cachorro(dt: float) -> void:
	var s: NightSim = j.sim
	if _late > 0.0:
		_late -= dt
		if _late <= 0.0:
			_cao = randf_range(25.0, 50.0)
			_fareja = randf() < 0.5
		return
	_cao -= dt
	var vem: float = s.director.prox - s.t
	if s.guarita.queda or not s.roteiro.band.is_empty() or s.t_escolha < INF or s.t < 20.0 or s.t >= s.hora_s("05:30"):
		return
	if _cao <= 0.0 and (vem < 3.4 if _fareja else vem > 6.0):
		_late = 4.4
		Sfx.toca("cachorro", 0.06 if j.cena_mic() else 0.2)
		Sfx.legenda_som("S_CAO")


func _cao_cala() -> void:
	if _late > 0.0:
		_late = 0.0
		_cao = randf_range(35.0, 70.0)
		_fareja = randf() < 0.5
		Sfx.corta("cachorro", 0.05)
		Sfx.legenda_som("S_CAO_CALA")
