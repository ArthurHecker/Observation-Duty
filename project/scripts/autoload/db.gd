extends Node
## Dados do jogo, abertos uma vez. Avisa no console o que estiver errado.

var dados := Dados.new()
var visuais: Dictionary:
	get: return dados.visuais


func _init() -> void:
	dados.abre()
	for e in dados.erros:
		push_error("DADOS: " + e)
		printerr("DADOS: ", e)


## O nome público, na língua atual. Troca-se em data/game.json → "nome" (fora do jogo, em project.godot e export_presets.cfg).
func nome() -> String:
	var n: Dictionary = dados.jogo.nome
	return String(n.get("en" if TranslationServer.get_locale().begins_with("en") else "pt_BR", ""))
