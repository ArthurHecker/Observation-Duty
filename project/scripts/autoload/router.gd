extends CanvasLayer
## Troca de telas com escurecimento curto. As telas são nós montados por código (scripts/ui).

signal trocou(nome: String)
const TELAS := {
	"aviso": "res://scripts/ui/tela_aviso.gd", "menu": "res://scripts/ui/tela_menu.gd", "prologo": "res://scripts/ui/tela_prologo.gd", "jogo": "res://scripts/ui/tela_jogo.gd",
	"laudo": "res://scripts/ui/tela_laudo.gd", "dia": "res://scripts/ui/tela_dia.gd", "noites": "res://scripts/ui/tela_noites.gd", "arquivo": "res://scripts/ui/tela_arquivo.gd",
	"opcoes": "res://scripts/ui/tela_opcoes.gd", "final": "res://scripts/ui/tela_final.gd", "gameover": "res://scripts/ui/tela_gameover.gd", "creditos": "res://scripts/ui/tela_creditos.gd",
	"almoxarifado": "res://scripts/ui/tela_almoxarifado.gd", "cobertura": "res://scripts/ui/tela_cobertura.gd"}
var raiz: Node
var atual: Control
var nome := ""
var _veu: ColorRect
var _indo := false
var _med: Label
var _t_med := 0.0
var _pior := 0.0


func _ready() -> void:
	layer = 100
	process_mode = Node.PROCESS_MODE_ALWAYS
	_veu = ColorRect.new()
	_veu.color = Color.BLACK
	_veu.set_anchors_preset(Control.PRESET_FULL_RECT)
	_veu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_veu.modulate.a = 0.0
	add_child(_veu)
	medidor(Settings.pega("fps"))


## Contador de quadros escondido: Opções, cinco toques no número da versão. Serve para medir no celular.
func medidor(liga: bool) -> void:
	if _med != null:
		_med.queue_free()
		_med = null
	if not liga:
		return
	_med = Label.new()
	_med.position = Vector2(24, 10)
	_med.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_med.add_theme_font_size_override("font_size", 30)
	_med.add_theme_color_override("font_color", Color(0.55, 1.0, 0.6))
	_med.add_theme_color_override("font_outline_color", Color.BLACK)
	_med.add_theme_constant_override("outline_size", 8)
	add_child(_med)
	_pior = 0.0


func _process(dt: float) -> void:
	if _med == null:
		return
	_pior = maxf(_pior, dt)
	_t_med += dt
	if _t_med >= 0.5:
		_med.text = "%d fps · %.0f ms · %.0f MB · %.0f MB" % [Engine.get_frames_per_second(), _pior * 1000.0, OS.get_static_memory_usage() / 1048576.0, Performance.get_monitor(Performance.RENDER_VIDEO_MEM_USED) / 1048576.0]
		_t_med = 0.0
		_pior = 0.0


func vai(para: String, dados := {}, tempo := 0.35) -> void:
	if _indo:
		return
	_indo = true
	_veu.mouse_filter = Control.MOUSE_FILTER_STOP
	if atual != null and tempo > 0.0:
		var tw := create_tween()
		tw.tween_property(_veu, "modulate:a", 1.0, tempo)
		await tw.finished
	_veu.modulate.a = 1.0
	if atual != null:
		atual.queue_free()
		atual = null
	get_tree().paused = false
	var s: GDScript = load(TELAS[para])
	atual = s.new()
	atual.name = para
	atual.set_anchors_preset(Control.PRESET_FULL_RECT)
	if atual.has_method("recebe"):
		atual.recebe(dados)
	raiz.add_child(atual)
	nome = para
	trocou.emit(para)
	await get_tree().process_frame
	var tw2 := create_tween()
	tw2.tween_property(_veu, "modulate:a", 0.0, tempo)
	_veu.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_indo = false
