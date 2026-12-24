extends Node
## Carrega todos os scripts do projeto e mostra erros de compilação.
## Rodar: godot --headless --path project res://tests/parse_check.tscn
func _ready() -> void:
	var bad := 0
	var files := _scan("res://scripts") + _scan("res://tests")
	for f in files:
		if f == get_script().resource_path:
			continue                                                # recarregar a si mesmo derruba o Godot
		var s: GDScript = ResourceLoader.load(f, "", ResourceLoader.CACHE_MODE_IGNORE)
		if s == null or not s.can_instantiate():
			print("FALHOU: ", f)
			bad += 1
	print("Scripts verificados: ", files.size(), " | com erro: ", bad)
	get_tree().quit(1 if bad > 0 else 0)

func _scan(dir: String) -> Array:
	var out := []
	for f in DirAccess.get_files_at(dir):
		if f.ends_with(".gd"):
			out.append(dir.path_join(f))
	for d in DirAccess.get_directories_at(dir):
		out.append_array(_scan(dir.path_join(d)))
	return out
