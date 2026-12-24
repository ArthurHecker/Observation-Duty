extends Node
## Sem anúncios na versão 1 (data/game.json → "anuncios"). O encaixe fica aqui para depois.

func pode() -> bool:
	return bool(DB.dados.jogo.get("anuncios", false))


func intervalo(depois: Callable) -> void:
	depois.call()
