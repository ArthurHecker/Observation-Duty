class_name Carga
extends Control
## "Ligando as câmeras": abre o que a noite vai usar antes de o relógio andar, uma coisa por quadro, e desenha cada shader uma vez,
## para o primeiro uso não travar. Depois segue por baixo da noite, abrindo aos poucos as imagens do que nasceu e do que está para acontecer.

signal pronta
const ARTE := "res://assets/guarita/"
const PAUSA := 0.12                           # segundos entre uma imagem e outra, durante a noite
const FAXINA := 5.0                           # de quanto em quanto tempo solta o que não serve mais
var discreta := false                         # vindo do prólogo, o quarto já está na tela: nada de tela preta
var _fila: Array[Callable] = []
var _total := 1
var _guarda := []                             # o que foi aberto fica na memória até a noite acabar
var _barra: Control
var _quentes := {}
var _t := 0.0
var _faxina := 0.0


func prepara(cameras: Array, noite: int, antes: Array, depois: Array) -> void:
	Placas.solta_tudo()                                              # as imagens da noite anterior
	for f in antes:
		_fila.append(f)
	for c in cameras:
		if Placas.existe(c):
			_fila.append(func(): Placas.abre(c).aquece_base(noite))
	for i in 5:
		_fila.append(func(): Atores.aquece("lavador%d" % i))
	for f in ["ladrao0", "ladrao1", "ladrao_tv"]:
		_fila.append(func(): Atores.aquece(f))
	for p in [ARTE, Fantasma.PASTA]:
		for a in ResourceLoader.list_directory(p):
			if not a.ends_with("/"):
				_fila.append(func(): _guarda.append(load(p + a)))
	for id in DB.dados.fantasmas:                                    # quem a câmera fantasma mostra nas câmeras desta noite
		if cameras.has(DB.dados.fantasmas[id].comodo):
			for i in DB.dados.fantasmas[id].q.size():
				_fila.append(func(): Fantasma.figura("casa/%s_%d" % [id, i]))
	for f in depois:
		_fila.append(f)
	_total = _fila.size()


func _ready() -> void:
	Tema.cheio(self)
	if discreta:
		return
	add_child(Tema.fundo())
	var l := Tema.rotulo(tr("CARREGANDO"), 40, Tema.CINZA, "cam")
	l.horizontal_alignment = HORIZONTAL_ALIGNMENT_CENTER
	l.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
	Tema.cheio(l)
	l.offset_bottom = -60
	add_child(l)
	_barra = Control.new()
	Tema.cheio(_barra)
	_barra.draw.connect(func():
		var c := size / 2 + Vector2(-240, 40)
		_barra.draw_rect(Rect2(c, Vector2(480, 5)), Color(1, 1, 1, 0.12))
		_barra.draw_rect(Rect2(c, Vector2(480.0 * (1.0 - float(_fila.size()) / _total), 5)), Tema.CLARO))
	add_child(_barra)


## Um quadradinho com cada shader, atrás da imagem da câmera: o motor compila tudo agora, e não no meio da noite.
func prova(pai: Control, lugar: int) -> void:
	for s in (["simples", "simples_gente", "simples_perto", "simples_rosto", "simples_termo"] if Video.simples() else ["placa", "cctv", "mini"]) + ["fantasma", "guarita", "tela_viva", "chuva_vidro", "interfone", "turvo", "palpebra"]:
		var q := ColorRect.new()
		q.size = Vector2(4, 4)
		q.position = Vector2(960, 540)
		q.mouse_filter = Control.MOUSE_FILTER_IGNORE
		q.material = ShaderMaterial.new()
		q.material.shader = load("res://shaders/%s.gdshader" % s)
		pai.add_child(q)
		pai.move_child(q, lugar)
		pronta.connect(q.queue_free)


func trabalhando() -> bool:
	return not _fila.is_empty()


func passo() -> void:
	(_fila.pop_front() as Callable).call()
	if _barra != null:
		_barra.queue_redraw()
	if _fila.is_empty():
		visible = false
		pronta.emit()


## Durante a noite: no máximo uma imagem a cada PAUSA. Primeiro o que vai acontecer na frente do jogador; depois o que já está acontecendo;
## por fim o que está marcado para logo.
func adianta(s: NightSim, dt: float) -> void:
	_t += dt
	_faxina += dt
	if _faxina > FAXINA:
		_faxina = 0.0
		for k in Placas.solta_paradas(_ainda(s)):
			_quentes.erase(k)
	if _t < PAUSA:
		return
	_t = 0.0
	if not s.director.armado.is_empty() and (_uma(s, s.director.armado.comodo, s.director.armado.def.id) or _outro_lado(s, s.director.armado.def)):
		return
	for a in s.ativas:
		if _uma(s, a.comodo, a.id) or _outro_lado(s, a.def):
			return
	if s.noite == 3 and _abre(s, s.ela.comodo, "ela_" + String(s.ela.comodo)):
		return
	for id in _do_roubo(s):
		if _uma(s, s.db.por_id[id].comodo, id) or _outro_lado(s, s.db.por_id[id]):
			return
	for p in s.roteiro.pend:
		if float(p.t) - s.t < 30.0:
			for id in Dados.imagens(p.ev).slice(0, 2):
				if _uma(s, s.db.por_id[id].comodo, id):
					return


## Num roubo em curso: a próxima parada deles e o que a casa vai deixar.
func _do_roubo(s: NightSim) -> Array:
	var b: Dictionary = s.roteiro.band
	if b.is_empty():
		return []
	var l: Array = b.ev.etapas.slice(int(b.i) + 1, int(b.i) + 2).map(func(q): return q[0])
	if b.ev.has("corpo") and not b.has("corpo"):
		l.append(b.ev.corpo)
	return l


## As imagens que a noite ainda vai mostrar: o que está na casa, o que vai acontecer logo e as portas da equipe.
func _ainda(s: NightSim) -> Dictionary:
	var d := {}
	for a in s.ativas:
		d[_imagem(s, a.id)] = true
	if not s.director.armado.is_empty():
		d[_imagem(s, s.director.armado.def.id)] = true
	for id in _do_roubo(s):
		d[_imagem(s, id)] = true
	for p in s.roteiro.pend:
		if float(p.t) - s.t < 60.0:
			for id in Dados.imagens(p.ev).slice(0, 2):
				d[_imagem(s, id)] = true
	for id in s.db.visuais:
		if s.db.visuais[id].get("tipo", "") == "aberta":
			d[_imagem(s, id)] = true
	return d


func _imagem(s: NightSim, id: String) -> String:
	return s.db.visuais.get(id, {}).get("imagem", id)


func _uma(s: NightSim, comodo: String, id: String) -> bool:
	return _abre(s, comodo, _imagem(s, id))


## A porta que isto mexe, na câmera do cômodo vizinho.
func _outro_lado(s: NightSim, d: Dictionary) -> bool:
	return d.get("viz", []).any(func(v): return _uma(s, v[0], v[2]))


func _abre(s: NightSim, comodo: String, imagem: String) -> bool:
	var k := comodo + "/" + imagem
	if _quentes.has(k) or not Placas.existe(comodo):
		return false
	if Placas.abre(comodo).aquece_uma(imagem, s.noite):
		return true
	_quentes[k] = true
	return false
