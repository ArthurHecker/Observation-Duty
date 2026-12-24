class_name Atores
extends Node
## Gente andando pela placa: um SubViewport 3D com a mesma câmera do cômodo e só as figuras.
## Cada ator: {fig, x, y, z, rz (graus, convenção do cômodo), fase, passo, claro, olha (0 a 1: a máscara virada para a câmera)}

const PASTA := "res://assets/figuras/"
const CEU := 0.16                            # quanto do dia, na Frente, vem do céu e quanto vem do sol
const SOL := 0.62
const SOL_FORA: Array[Vector4] = [Vector4(-30.0, 40.0, -14.0, 2696.0), Vector4.ZERO, Vector4.ZERO]      # longe: a luz chega paralela (força = distância ao quadrado)
var tam := MonitorCam.TAM
var _vp: SubViewport
var _cam: Camera3D
var _placa: Placas
var _nos := {}
var _mats: Array[ShaderMaterial] = []
var _malhas := {}
static var _cenas := {}                      # as figuras já abertas: trocar de câmera não lê o arquivo de novo


func _ready() -> void:
	_vp = SubViewport.new()
	_vp.size = tam
	_vp.transparent_bg = true
	_vp.own_world_3d = true
	_vp.render_target_update_mode = SubViewport.UPDATE_DISABLED
	_vp.msaa_3d = Viewport.MSAA_2X if tam.x > 400 else Viewport.MSAA_DISABLED
	add_child(_vp)
	_cam = Camera3D.new()
	_vp.add_child(_cam)


func textura() -> Texture2D:
	return _vp.get_texture()


func cena(p: Placas) -> void:
	_placa = p
	p.camera_em(_cam)
	for n in _nos.values():
		n.queue_free()
	_nos.clear()
	_mats.clear()


func _material() -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/figura.gdshader")
	var pf := _placa.profundidade()
	m.set_shader_parameter("prof", pf.tex)
	m.set_shader_parameter("zmax", pf.zmax)
	var l: Dictionary = _placa.cab.luz
	for par in [["lam", "lamp", 4], ["out", "out", 3]]:
		for i in par[2]:
			var q: Array = l[par[1]].luz
			m.set_shader_parameter("%s%d" % [par[0], i], Vector4(q[i][0], q[i][2], -q[i][1], q[i][3]) if i < q.size() else Vector4.ZERO)
	m.set_shader_parameter("ir", l.ir.base)
	m.set_shader_parameter("olho_cam", _cam.position)
	return m


static func _figura(nome: String) -> Node3D:
	if not _cenas.has(nome):
		_cenas[nome] = load(PASTA + nome + ".glb") if ResourceLoader.exists(PASTA + nome + ".glb") else null
	return (_cenas[nome] as PackedScene).instantiate() if _cenas[nome] != null else Node3D.new()


static func aquece(nome: String) -> void:
	_figura(nome).free()


## A máscara procurando a câmera: até onde um pescoço vai, e um pouco além.
func _cabeca(n: Node3D, olha: float) -> Vector3:
	var topo: float = n.get_meta("topo")
	if olha <= 0.0:
		return Vector3(0, 0, topo)
	var d := (_cam.position - n.position - Vector3(0, topo - 0.16, 0)).rotated(Vector3.UP, -n.rotation.y)
	var giro := clampf(atan2(d.x, d.z), -1.85, 1.85)
	return Vector3(giro * olha, clampf(atan2(d.y, Vector2(d.x, d.z).length()) + 0.20, 0.0, 0.85) * olha, topo)


## De dia o cômodo inteiro rebate a claridade da janela, e cada câmera abre a exposição de um jeito.
## Devolve [quanto a luz muda para o pano sair com a mesma claridade em todos os cômodos, a claridade rebatida].
func _acerto_dia() -> Array:
	var l: Dictionary = _placa.cab.luz
	var s: Array = _placa.cab.sol
	var w := 0.0
	for q in l.out.luz:
		w += float(q[3])
	var rebate := maxf(float(l.out.base), 0.045 * w)
	var e := float(l.amb.base) * float(s[0]) + (rebate + 0.1 * w) * float(s[2])
	return [0.34 * pow(0.947 / (0.34 * float(_placa.cab.expo)), 1.613) / maxf(e, 0.01), rebate]


func mostra(lista: Array, pesos: Vector4, dia: bool) -> void:
	var l: Dictionary = _placa.cab.luz
	var fundo := Vector4(l.amb.base, l.lamp.base, l.out.base, 0)
	var fora: bool = _placa.cab.get("fora", false)
	if dia and fora:                                               # ao ar livre: céu nublado por igual e um sol fraco, alto, de um lado só
		var e := 0.34 * pow(0.947 / (0.34 * float(_placa.cab.expo)), 1.613)
		pesos = Vector4(CEU * e, 0.0, SOL * e, 0.0)
		fundo = Vector4(1.0, 0.0, 0.0, 0.0)
	elif dia:
		var k := _acerto_dia()
		pesos *= k[0]
		fundo.z = k[1]
	var vivos := {}
	for i in lista.size():
		var a: Dictionary = lista[i]
		var k: String = "%s#%s" % [a.fig, a.get("n", i)]
		vivos[k] = true
		if not _nos.has(k):
			var no := _figura(a.fig)
			var m := _material()
			var topo := 1.8
			for mi in no.find_children("*", "MeshInstance3D", true, false):
				mi.material_override = m
				topo = mi.get_aabb().end.y
			no.set_meta("topo", topo)
			var s := MeshInstance3D.new()
			var pm := PlaneMesh.new()
			pm.size = Vector2(1.5, 1.1)
			s.mesh = pm
			s.name = "sombra"
			var ms := ShaderMaterial.new()
			ms.shader = preload("res://shaders/sombra_figura.gdshader")
			ms.set_shader_parameter("prof", m.get_shader_parameter("prof"))
			ms.set_shader_parameter("zmax", m.get_shader_parameter("zmax"))
			s.material_override = ms
			s.position.y = 0.02
			no.add_child(s)
			m.set_shader_parameter("costura", 1.0 if String(a.fig).begins_with("lavador") else 0.0)
			no.set_meta("m", m)
			no.set_meta("out", range(3).map(func(j): return m.get_shader_parameter("out%d" % j)))
			_vp.add_child(no)
			_nos[k] = no
		var n: Node3D = _nos[k]
		n.visible = true
		n.position = Placas.gd([a.x, a.y, a.get("z", 0.0)])
		n.rotation.y = deg_to_rad(a.get("rz", 0.0))
		var mm: ShaderMaterial = n.get_meta("m")
		mm.set_shader_parameter("pesos", pesos)
		if fora:
			for j in 3:
				mm.set_shader_parameter("out%d" % j, SOL_FORA[j] if dia else n.get_meta("out")[j])
		mm.set_shader_parameter("fundo", fundo)
		mm.set_shader_parameter("fase", a.get("fase", 0.0))
		mm.set_shader_parameter("passo", a.get("passo", 0.0))
		mm.set_shader_parameter("claro", a.get("claro", 1.0))
		mm.set_shader_parameter("cabeca", _cabeca(n, float(a.get("olha", 0.0))))
		n.get_node("sombra").visible = a.get("sombra", true)
	for k in _nos:
		if not vivos.has(k):
			_nos[k].visible = false
	if not lista.is_empty():
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE
