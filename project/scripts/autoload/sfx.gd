extends Node
## Som do jogo. No Android, tocadores do Godot; no navegador, o Web Audio da página (deploy/web/audio.html), que é o
## caminho que funciona no celular. Todo som tem um id em assets/audio/indice.json: {dur, laco, grupo}.

signal legenda(texto: String, dura: float, quem: String)
signal fala_acabou(id: String)
signal tocou(id: String, vol: float)
const PASTA := "res://assets/audio/"
var indice := {}
var falando := ""
var abafado := 0.0                         # microfone ligado abafa a guarita
var mudos := {}
var _web := false
var _js: JavaScriptObject
var _lacos := {}                           # id → {no, vol, alvo, vel}
var _livres: Array[AudioStreamPlayer] = []
var _quem := {}                            # tocador → id do som curto que está nele
var _fala_ate := 0.0
var _t := 0.0
var _fila: Array = []
var _no_fala: AudioStreamPlayer
var _depois := Callable()


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	var a: Variant = Dados.le(PASTA + "indice.json")
	if a is Dictionary:
		indice = a
	_web = OS.has_feature("web")
	if _web:
		_js = JavaScriptBridge.get_interface("__v13")
	for i in (0 if _web else 14):
		var p := AudioStreamPlayer.new()
		add_child(p)
		_livres.append(p)
	_no_fala = AudioStreamPlayer.new()
	add_child(_no_fala)
	Settings.mudou.connect(func(_k): _aplica())
	_aplica()


func _grupo(id: String) -> float:
	match String(indice.get(id, {}).get("grupo", "efeitos")):
		"musica": return float(Settings.pega("musica"))
		"voz": return float(Settings.pega("voz"))
	return float(Settings.pega("efeitos"))


func tem(id: String) -> bool:
	return indice.has(id)


func dura(id: String) -> float:
	return float(indice.get(id, {}).get("dur", 0.0))


## Sons curtos. vol 0 a 1, tom = velocidade, pan −1 a 1.
func toca(id: String, vol := 1.0, tom := 1.0, pan := 0.0, atraso := 0.0) -> void:
	if not indice.has(id):
		return
	if atraso > 0.0:
		get_tree().create_timer(atraso, true).timeout.connect(func(): toca(id, vol, tom, pan))
		return
	var v := vol * _grupo(id)
	if v <= 0.001:
		return
	tocou.emit(id, vol)
	if _web:
		if _js != null:
			_js.toca(id, v, tom, pan)
		return
	for p in _livres:
		if not p.playing:
			p.stream = _som(id)
			p.volume_db = linear_to_db(v)
			p.pitch_scale = tom
			p.play()
			_quem[p] = id
			return


## Corta os sons curtos cujo id começa assim (a voz do rádio quando ele é desligado, a do portão quando a conversa acaba).
func corta(prefixo: String, tempo := 0.2) -> void:
	if _web:
		if _js != null:
			_js.corta(prefixo, tempo)
		return
	for p in _livres:
		if p.playing and String(_quem.get(p, "")).begins_with(prefixo):
			var tw := create_tween()
			tw.tween_property(p, "volume_db", -60.0, tempo)
			tw.tween_callback(p.stop)


## Sons contínuos: liga, muda o volume aos poucos ou desliga (vol 0).
func laco(id: String, vol: float, tempo := 1.0, tom := 1.0) -> void:
	if not indice.has(id):
		return
	var l: Dictionary = _lacos.get(id, {})
	if l.is_empty():
		if vol <= 0.0:
			return
		l = {"no": null, "vol": 0.0, "alvo": 0.0, "vel": 1.0, "tom": tom}
		_lacos[id] = l
		if not _web:
			var p := AudioStreamPlayer.new()
			p.stream = _som(id, true)
			p.volume_db = -80.0
			p.pitch_scale = tom
			add_child(p)
			p.play()
			l.no = p
	if is_equal_approx(l.alvo, vol) and is_equal_approx(l.tom, tom):
		return
	l.alvo = vol
	l.vel = absf(vol - l.vol) / maxf(tempo, 0.02)
	l.tom = tom
	if _web and _js != null:
		_js.laco(id, vol * _grupo(id), tempo, tom)
	elif l.no != null:
		l.no.pitch_scale = tom


func para_lacos(tempo := 0.6, menos := []) -> void:
	for id in _lacos.keys():
		if not menos.has(id):
			laco(id, 0.0, tempo)


func _som(id: String, laco_ := false) -> AudioStream:
	var s: AudioStream = load(PASTA + id + ".ogg")
	if s is AudioStreamOggVorbis:
		s.loop = laco_
	return s


## Fala com legenda. A chave da legenda é FALA_<id>; "quem" vem do índice.
func fala(id: String, na_fila := true, depois := Callable()) -> void:
	if falando != "" and na_fila:
		_fila.append([id, depois])
		return
	para_fala(false)
	falando = id
	_depois = depois
	var tx := tr("FALA_" + id)
	var q: Dictionary = indice.get("v_" + id.to_lower(), {})
	var d := float(q.get("dur", clampf(tx.length() * 0.065, 1.6, 9.0)))
	_fala_ate = _t + d + 0.15
	var tem: bool = indice.has("v_" + id.to_lower()) and DB.dados.jogo.get("vozes", true)      # sem voz, a legenda aparece sempre
	if Settings.pega("legendas") or not tem:
		legenda.emit(tx, d + 0.5, id)
	if tem:
		if _web:
			if _js != null:
				_js.fala("v_" + id.to_lower(), float(Settings.pega("voz")) * (1.0 - 0.6 * abafado))
		else:
			_no_fala.stream = _som("v_" + id.to_lower())
			_no_fala.volume_db = linear_to_db(maxf(0.001, float(Settings.pega("voz")) * (1.0 - 0.6 * abafado)))
			_no_fala.play()


func para_fala(limpa := true) -> void:
	if limpa:
		_fila.clear()
	if falando == "":
		return
	falando = ""
	_no_fala.stop()
	if _web and _js != null:
		_js.para_fala()
	legenda.emit("", 0.0, "")


## Legenda de som (para quem não ouve), só com a opção ligada.
func legenda_som(chave: String, d := 2.0) -> void:
	if Settings.pega("legendas_som"):
		legenda.emit(tr(chave), d, "som")


func _aplica() -> void:
	for id in _lacos:
		var l: Dictionary = _lacos[id]
		if _web and _js != null:
			_js.laco(id, l.alvo * _grupo(id), 0.2, l.tom)


func _process(dt: float) -> void:
	_t += dt
	if falando != "" and _t >= _fala_ate:
		var f := falando
		falando = ""
		var dp := _depois
		_depois = Callable()
		fala_acabou.emit(f)
		if dp.is_valid():
			dp.call()
		if falando == "" and not _fila.is_empty():
			var q: Array = _fila.pop_front()
			fala(q[0], true, q[1])
	for id in _lacos.keys():
		var l: Dictionary = _lacos[id]
		if l.vol != l.alvo:
			l.vol = move_toward(l.vol, l.alvo, l.vel * dt)
		if l.no != null:
			l.no.volume_db = linear_to_db(maxf(0.0001, l.vol * _grupo(id) * (1.0 - 0.75 * abafado * float(indice[id].get("guarita", 0.0)))))
		if l.vol <= 0.0 and l.alvo <= 0.0:
			if l.no != null:
				l.no.queue_free()
			_lacos.erase(id)


func _notification(o: int) -> void:
	if o == NOTIFICATION_APPLICATION_FOCUS_OUT or o == NOTIFICATION_APPLICATION_PAUSED:
		AudioServer.set_bus_mute(0, true)
	elif o == NOTIFICATION_APPLICATION_FOCUS_IN or o == NOTIFICATION_APPLICATION_RESUMED:
		AudioServer.set_bus_mute(0, false)
