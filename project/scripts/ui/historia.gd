class_name Historia
## A história do caso em capítulos, que se abrem conforme o jogador avança. Lê o Perfil e não decide nada do jogo.

const CAPS := ["VEU", "NUMEROS", "MANHA", "ALBERTINA", "DOZE", "ROSA", "POCO", "LAVADORES", "SOL"]
const IMAGEM := {"VEU": "gente/lavadores", "NUMEROS": "gente/ademar", "MANHA": "cam/vo", "ALBERTINA": "gente/albertina", "DOZE": "gente/doze", "ROSA": "provas/e1", "POCO": "cam/porao", "LAVADORES": "gente/lavadores"}


## Chegou a algum dos três finais. Perder a noite também entra na lista de finais, e isso não conta como terminar.
static func terminou() -> bool:
	return ["transferencia", "lavado", "olhos"].any(func(f): return Profile.tem("finais", f))


static func aberto(c: String) -> bool:
	var viu := func(l: Array) -> bool: return l.any(func(e): return Profile.tem("evidencias", e))
	var noite := 4 if terminou() else int(Profile.d.noite)
	match c:
		"VEU", "NUMEROS", "MANHA":
			return Profile.d.prologo
		"ALBERTINA":
			return noite >= 2
		"DOZE":
			return noite >= 3 or viu.call(["E2", "E8", "E11"])
		"ROSA":
			return noite >= 3
		"POCO":
			return noite >= 4 or viu.call(["E10"])
		"LAVADORES":
			return noite >= 4 or viu.call(["E11"])
		"SOL":
			return terminou()
	return false


## Capítulos abertos que ainda não foram lidos, do mais antigo ao mais novo.
static func novos() -> Array:
	return CAPS.filter(func(c): return aberto(c) and not Profile.tem("lidos", c))
