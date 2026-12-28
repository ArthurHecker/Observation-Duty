class_name Atores
extends Node
## Gente andando pela placa: um SubViewport 3D com a mesma câmera do cômodo e só as figuras.
## Cada ator: {fig, x, y, z, rz (graus, convenção do cômodo), fase, passo, claro, olha (0 a 1: a máscara virada para a câmera)}
## O ladrão (fig ladrao*) traz também pose (o que Ladrao.pose devolve) e luz (força da lanterna; 0 apagada).

const PASTA := "res://assets/figuras/"
const CEU := 0.16                            # quanto do dia, na Frente, vem do céu e quanto vem do sol
const SOL := 0.62
const OBTURA := 0.075                        # quem passa correndo sai borrado: o tempo que a câmera fica aberta (s)
const FACHO := 9.0                          # a força da lanterna, na mesma medida das lâmpadas do cômodo
const SOL_FORA: Array[Vector4] = [Vector4(-30.0, 40.0, -14.0, 2696.0), Vector4.ZERO, Vector4.ZERO]      # longe: a luz chega paralela (força = distância ao quadrado)
var tam := MonitorCam.TAM
var _vp: SubViewport
var _cam: Camera3D
var _placa: Placas
var _nos := {}
var _mats: Array[ShaderMaterial] = []
var _malhas := {}
var _fachos: Array[MeshInstance3D] = []      # a lanterna de cada ladrão: um quadro do tamanho da imagem, que só soma luz
var _noite := 1
var rastro := Vector2.ZERO                   # quanto quem corre anda na imagem enquanto a câmera está aberta (0 a 1 da largura e da altura)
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


func cena(p: Placas, noite := 1) -> void:
	_placa = p
	_noite = noite
	p.camera_em(_cam)
	for n in _nos.values():
		n.queue_free()
	for f in _fachos:
		f.queue_free()
	_fachos.clear()
	_nos.clear()
	_mats.clear()


func _material(ossos := false) -> ShaderMaterial:
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/ladrao.gdshader") if ossos else preload("res://shaders/figura.gdshader")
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


## tampas: quem está parado no cômodo e pode cobrir quem anda (MonitorCam._tampas); vai: a pose de quem percebeu você (Chega.pose), que é a primeira delas.
func mostra(lista: Array, pesos: Vector4, dia: bool, tampas := [], vai := {}) -> void:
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
	var fachos := []
	rastro = Vector2.ZERO
	for i in lista.size():
		var a: Dictionary = lista[i]
		var k: String = "%s#%s" % [a.fig, a.get("n", i)]
		vivos[k] = true
		if not _nos.has(k):
			var no := _figura(a.fig)
			var m := _material(String(a.fig).begins_with("ladrao"))
			var topo := 1.8
			for mi in no.find_children("*", "MeshInstance3D", true, false):
				mi.material_override = m
				topo = mi.get_aabb().end.y
				if a.has("pose"):
					mi.custom_aabb = AABB(Vector3(-1.5, -0.2, -1.5), Vector3(3.0, 2.4, 3.0))      # quem mexe os pontos é o shader: a caixa da malha parada não serve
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
		var rz := deg_to_rad(a.get("rz", 0.0))
		var cai := float(a.get("cai", 0.0))                              # de pé (0) ou de bruços no chão (1), meio de lado
		n.basis = Basis(Vector3.UP, rz) * Basis(Vector3.RIGHT, cai * PI * 0.5) * Basis(Vector3.UP, cai * 0.55)
		n.scale = a.get("esc", Vector3.ONE)
		n.position.y += 0.17 * cai
		var mm: ShaderMaterial = n.get_meta("m")
		mm.set_shader_parameter("cai", cai)
		_tampa(mm, tampas, vai)
		mm.set_shader_parameter("pesos", pesos)
		if fora:
			for j in 3:
				mm.set_shader_parameter("out%d" % j, SOL_FORA[j] if dia else n.get_meta("out")[j])
		mm.set_shader_parameter("fundo", fundo)
		mm.set_shader_parameter("fase", a.get("fase", 0.0))
		mm.set_shader_parameter("passo", a.get("passo", 0.0))
		mm.set_shader_parameter("claro", a.get("claro", 1.0))
		mm.set_shader_parameter("alma", a.get("alma", 0.0))
		mm.set_shader_parameter("cabeca", _cabeca(n, float(a.get("olha", 0.0))))
		var so: MeshInstance3D = n.get_node("sombra")
		so.visible = a.get("sombra", true)
		so.top_level = cai > 0.0
		if cai > 0.0:                                                    # a sombra fica no chão, embaixo do corpo deitado
			so.global_transform = Transform3D(Basis(Vector3.UP, rz) * Basis.from_scale(Vector3(0.75, 1.0, 1.0 + 0.9 * cai)), Placas.gd([a.x, a.y, a.get("z", 0.0)]) + Basis(Vector3.UP, rz) * Vector3(0.0, 0.02, 0.85 * cai))
		else:
			so.transform = Transform3D(Basis.IDENTITY, Vector3(0.0, 0.02, 0.0))
		if a.has("vel"):
			var meio := n.position + Vector3(0.0, 0.95, 0.0)
			var anda := Placas.gd([a.vel.x, a.vel.y, 0.0]) * OBTURA * 0.5
			if not _cam.is_position_behind(meio + anda) and not _cam.is_position_behind(meio - anda):
				rastro = ((_cam.unproject_position(meio + anda) - _cam.unproject_position(meio - anda)) / Vector2(tam)).limit_length(0.16)
		if a.has("pose"):
			var luz := float(a.get("luz", 1.0))
			mm.set_shader_parameter("osso", a.pose.osso)
			mm.set_shader_parameter("lente", clampf(luz, 0.0, 1.0))
			var de: Vector3 = n.transform * (a.pose.luz[0] as Vector3)
			var para: Vector3 = (n.transform.basis * (a.pose.luz[1] as Vector3)).normalized()
			mm.set_shader_parameter("mao", Vector4(de.x + para.x * 0.75, maxf(de.y + para.y * 0.75, 0.15), de.z + para.z * 0.75, 0.10 * luz))      # o que a mancha de luz devolve para quem a segura
			fachos.append([de, para, luz])
	for k in _nos:
		if not vivos.has(k):
			_nos[k].visible = false
	_acende(fachos)
	if not lista.is_empty():
		_vp.render_target_update_mode = SubViewport.UPDATE_ONCE


## Os recortes de quem está parado: o shader de quem anda compara as distâncias, ponto a ponto.
static func _tampa(m: ShaderMaterial, l: Array, vai: Dictionary) -> void:
	for i in 3:
		if i >= l.size():
			m.set_shader_parameter("ocr%d" % i, Vector4.ZERO)
			continue
		m.set_shader_parameter("oc%d" % i, l[i].tex)
		m.set_shader_parameter("ocr%d" % i, l[i].ret)
		m.set_shader_parameter("ocl%d" % i, l[i].lim)
		m.set_shader_parameter("ocz%d" % i, l[i].z)
	m.set_shader_parameter("vai_s", Vector4.ZERO)
	if not l.is_empty() and l[0].vai:
		for k in vai:
			m.set_shader_parameter(k, vai[k])


## Cada lanterna acesa é um quadro do tamanho da imagem, na frente da câmera, desenhado depois das figuras: só soma luz.
func _acende(l: Array) -> void:
	while _fachos.size() < l.size():
		var f := MeshInstance3D.new()
		f.mesh = QuadMesh.new()
		f.extra_cull_margin = 16384.0
		f.position = Vector3(0, 0, -1)
		var m := ShaderMaterial.new()
		m.shader = preload("res://shaders/facho.gdshader")
		var pf := _placa.profundidade()
		var b := _placa.base(_noite)
		m.set_shader_parameter("prof", pf.tex)
		m.set_shader_parameter("zmax", pf.zmax)
		m.set_shader_parameter("base", b.tex)
		m.set_shader_parameter("lim", Vector4(b.lim.x + 0.5, b.lim.y + 0.5, b.lim.z + 0.5, b.lim.w + 0.5))
		m.set_shader_parameter("devolve", Vector2(b.esc.w, float(_placa.cab.luz.ir.base)))
		f.material_override = m
		_cam.add_child(f)
		_fachos.append(f)
	for i in _fachos.size():
		_fachos[i].visible = i < l.size() and l[i][2] > 0.0
		if _fachos[i].visible:
			var m: ShaderMaterial = _fachos[i].material_override
			m.set_shader_parameter("daqui", Vector4(l[i][0].x, l[i][0].y, l[i][0].z, FACHO * l[i][2]))
			m.set_shader_parameter("para", l[i][1])
			var olho := _cam.position - (l[i][0] as Vector3)            # a luz virada para a câmera ofusca, e risca a imagem de cima a baixo
			var onde := _cam.unproject_position(l[i][0]) / Vector2(tam) if not _cam.is_position_behind(l[i][0]) else Vector2.ZERO
			m.set_shader_parameter("cega", Vector4(onde.x, onde.y, smoothstep(0.90, 0.997, olho.normalized().dot(l[i][1])) * float(l[i][2]), -(_cam.global_transform.affine_inverse() * (l[i][0] as Vector3)).z))
