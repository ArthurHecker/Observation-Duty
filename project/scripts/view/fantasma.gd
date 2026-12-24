class_name Fantasma
extends TextureRect
## Uma figura que não está viva: o recorte (assets/ela) com o véu se mexendo. Serve na janela da guarita, nas câmeras e na foto.

const PASTA := "res://assets/ela/"
var nome := ""
static var _guarda := {}                    # o que já foi aberto não se abre de novo no meio da noite


static func novo(qual: String, sem := 0.0) -> Fantasma:
	var f := Fantasma.new()
	f.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	f.stretch_mode = TextureRect.STRETCH_SCALE
	f.mouse_filter = Control.MOUSE_FILTER_IGNORE
	var m := ShaderMaterial.new()
	m.shader = preload("res://shaders/fantasma.gdshader")
	m.set_shader_parameter("semente", sem)
	f.material = m
	f.veste(qual)
	return f


func veste(qual: String) -> void:
	if qual == nome:
		return
	nome = qual
	texture = figura(qual)


static func figura(qual: String) -> Texture2D:
	if not _guarda.has(qual):
		var p := PASTA + qual + ".webp"
		_guarda[qual] = load(p) if ResourceLoader.exists(p) else null
	return _guarda[qual]


func p(d: Dictionary) -> void:
	for k in d:
		material.set_shader_parameter(k, d[k])


## Largura para uma altura, sem deformar.
func aspecto() -> float:
	return 0.5 if texture == null else float(texture.get_width()) / texture.get_height()
