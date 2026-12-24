extends Node
## Texturas por shader (navegador). No renderizador de compatibilidade (o do WebGL2) o Godot 4.7
## põe as texturas do material nas unidades 0..N-1 e reserva as do TOPO para o motor. Com 16
## unidades (o que dão o ANGLE/D3D11 do Windows, o Metal do Mac/iPhone e quase todo celular):
##   3D: 15 rascunho, 14 radiance do céu, 13 atlas de sombra (sampler2DShadow), 12/11 lightmap,
##       10/9 cor/profundidade da tela, 8/7 sondas de reflexo, 6/5 luz de área;
##   2D (canvas_item): a textura do sprite na 0, as do material a partir da 1 e 9..14 reservadas.
## Textura do material numa unidade reservada = o WebGL recusa o desenho: o chão da partida saiu
## PRETO assim (field_yard com 14 texturas, a 14ª na unidade 13 da sombra). No desktop (32
## unidades) não aparece, por isso o teste. Reprova:
##   - shader 3D (spatial, sky, fog, particles) com mais de 10 texturas;
##   - shader 2D (canvas_item) com mais de 8.
## Conta os "uniform ... sampler*" (também global e arrays) depois do pré-processador: segue os
## #include e respeita #define/#undef/#ifdef/#ifndef/#if defined/#elif/#else/#endif (condição que
## não entende conta os dois lados: erra para mais).
## Rodar: godot --headless --path project res://tests/shader_check.tscn

const MAX_3D := 10
const MAX_2D := 8

var _re_sampler := RegEx.new()
var _re_type := RegEx.new()
var _re_defined := RegEx.new()

func _ready() -> void:
	_re_sampler.compile("(?:^|\\s)uniform\\s+(?:(?:lowp|mediump|highp)\\s+)?(?:[iu]?sampler(?:2D|2DArray|3D|Cube|CubeArray)|samplerExternalOES)\\s+\\w+\\s*(?:\\[\\s*(\\d+)\\s*\\])?")
	_re_type.compile("shader_type\\s+(\\w+)\\s*;")
	_re_defined.compile("^(!?)\\s*defined\\s*\\(?\\s*(\\w+)\\s*\\)?$")
	var files := _scan("res://")
	files.sort()
	var bad := 0
	var summary: Array = []
	for f in files:
		var r := _count(f)
		var lim := MAX_2D if r["type"] == "canvas_item" else MAX_3D
		var n: int = r["n"]
		summary.append("%s %d" % [f.get_file().get_basename(), n])
		if n > lim or r["err"] != "":
			bad += 1
			print("FALHA %s: %d texturas (%s, limite %d) %s" % [f, n, r["type"], lim, r["err"]])
	print("texturas por shader: ", ", ".join(summary))
	print("resultado: %d shaders, %d acima do limite (3D <= %d, 2D <= %d)" % [files.size(), bad, MAX_3D, MAX_2D])
	if files.is_empty():
		print("FALHA: nenhum .gdshader encontrado")
		bad += 1
	get_tree().quit(1 if bad > 0 else 0)

func _scan(dir: String) -> Array:
	var out := []
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gdshader"):
			out.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		if not d.begins_with("."):
			out.append_array(_scan(dir.path_join(d)))
	return out

## {"n": texturas, "type": shader_type, "err": problema ("" = nenhum)}
func _count(path: String) -> Dictionary:
	var st := {"defines": {}, "err": "", "depth": 0}
	var text := _expand(path, st)
	var m := _re_type.search(text)
	var n := 0
	for stmt in text.split(";"):
		var s := _re_sampler.search(stmt + " ")
		if s:
			n += int(s.get_string(1)) if s.get_string(1) != "" else 1
	return {"n": n, "type": m.get_string(1) if m else "?", "err": st["err"]}

## Texto ativo do arquivo (sem comentários, com os #include expandidos e os #if resolvidos).
func _expand(path: String, st: Dictionary) -> String:
	st["depth"] += 1
	if st["depth"] > 16:
		st["err"] = "#include em laço"
		return ""
	var f := FileAccess.open(path, FileAccess.READ)
	if f == null:
		st["err"] = "não abriu " + path
		return ""
	var src := _strip_comments(f.get_as_text())
	var out := PackedStringArray()
	# pilha: [ativo_no_pai, algum_ramo_já_valeu, ativo_agora]
	var stack: Array = []
	var active := true
	for raw in src.split("\n"):
		var line := raw.strip_edges()
		if line.begins_with("#"):
			var dir := line.substr(1).strip_edges()
			var word := dir.get_slice(" ", 0).get_slice("\t", 0)
			var arg := dir.substr(word.length()).strip_edges()
			match word:
				"ifdef", "ifndef", "if":
					var c := _cond(word, arg, st["defines"])
					stack.append([active, c != 0, active and c != 0])
					active = active and c != 0
					if c < 0: # não entendeu: conta os dois lados
						stack[-1][1] = false
				"elif":
					if stack.is_empty():
						continue
					var top: Array = stack[-1]
					var c := _cond("if", arg, st["defines"])
					var on: bool = top[0] and (not top[1] or c < 0) and c != 0
					top[1] = top[1] or (c > 0 and on)
					active = on
				"else":
					if stack.is_empty():
						continue
					var top: Array = stack[-1]
					active = top[0] and not top[1]
				"endif":
					if stack.is_empty():
						continue
					active = stack.pop_back()[0]
				"define":
					if active:
						st["defines"][arg.get_slice(" ", 0)] = true
				"undef":
					if active:
						st["defines"].erase(arg)
				"include":
					if active:
						var inc := arg.strip_edges().trim_prefix("\"").trim_suffix("\"")
						if not inc.begins_with("res://"):
							inc = path.get_base_dir().path_join(inc)
						out.append(_expand(inc, st))
			continue
		if active:
			out.append(raw)
	st["depth"] -= 1
	return "\n".join(out)

## 1 = verdadeira, 0 = falsa, -1 = não entendi (o chamador conta os dois lados)
func _cond(word: String, arg: String, defines: Dictionary) -> int:
	if word == "ifdef":
		return 1 if defines.has(arg) else 0
	if word == "ifndef":
		return 0 if defines.has(arg) else 1
	var a := arg.strip_edges()
	if a == "0":
		return 0
	if a == "1":
		return 1
	var m := _re_defined.search(a)
	if m:
		var has := defines.has(m.get_string(2))
		return 1 if has != (m.get_string(1) == "!") else 0
	return -1

## Tira // e /* */ (mantém as quebras de linha) sem mexer no que está entre aspas ("res://...").
func _strip_comments(src: String) -> String:
	var out := ""
	var i := 0
	var n := src.length()
	while i < n:
		var two := src.substr(i, 2)
		if two == "//":
			var e := src.find("\n", i)
			if e < 0:
				break
			i = e
		elif two == "/*":
			var e := src.find("*/", i + 2)
			var block := src.substr(i, (e if e >= 0 else n) - i)
			out += "\n".repeat(block.count("\n"))
			i = (e + 2) if e >= 0 else n
		elif src[i] == "\"":
			var e := src.find("\"", i + 1)
			if e < 0:
				e = n - 1
			out += src.substr(i, e + 1 - i)
			i = e + 1
		else:
			var j := i
			while j < n and src[j] != "\"" and src.substr(j, 2) != "//" and src.substr(j, 2) != "/*":
				j += 1
			out += src.substr(i, j - i)
			i = j
	return out
