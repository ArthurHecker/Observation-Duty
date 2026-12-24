extends Node
## Opções de conforto, som e idioma. Moram no perfil; aqui ficam os valores padrão e quem aplica.

signal mudou(chave: String)
const PADRAO := {"musica": 0.8, "voz": 1.0, "efeitos": 0.9, "sem_piscar": false, "grao_reduzido": false, "vibrar": true, "legendas": true, "legendas_som": false, "tam_legenda": 1, "idioma": "", "video_compativel": false, "fps": false, "tela_perto": false}


func _ready() -> void:
	var id: String = pega("idioma")
	if id == "":
		id = "pt_BR" if OS.get_locale().begins_with("pt") else "en"
	TranslationServer.set_locale(id)


func pega(k: String) -> Variant:
	return Profile.d.opcoes.get(k, PADRAO[k])


func poe(k: String, v: Variant) -> void:
	Profile.d.opcoes[k] = v
	if k == "idioma":
		TranslationServer.set_locale(v)
	Profile.salva()
	mudou.emit(k)


func vibra(ms: int, forca := -1.0) -> void:
	if pega("vibrar"):
		Input.vibrate_handheld(ms, forca)
