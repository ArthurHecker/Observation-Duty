class_name Ela
extends RefCounted
## Ela, na Noite 3: anda da cama até a guarita, só quando você não está olhando. Fica parada onde está, e nunca surge na câmera aberta.

const CAMINHO := {"vo": "corredor", "corredor": "sala", "sala": "frente", "frente": "guarita", "davi": "corredor", "cozinha": "sala"}
const POSES := {"sentada": "vo_ela_sentada", "pe": "vo_ela_em_pe", "cama": "vo_ela_cama"}
var solta := false
var comodo := "vo"
var ponto := 0
var pose := "pe"                           # no quarto: sentada | pe | cama
var sai := 0.0                             # quando ela quer mudar de cômodo
var olhada := 0.0
var desde := 0.0                           # quando chegou ao cômodo em que está
var escondida := false
var n := 0
const TIMIDA := 25.0                       # com você olhando para o cômodo aonde ela vai, ela espera até isto (s)
var _vai := ""                             # o próximo cômodo, já escolhido
var _volta := false                        # a equipe a levou de volta com a câmera do quarto aberta: só aparece quando você desviar o olhar


func comeca(s: NightSim) -> void:
	solta = true
	_no_quarto(s, 4.0)


func _no_quarto(s: NightSim, extra := 0.0) -> void:
	comodo = "vo"
	desde = s.t
	_vai = ""
	_volta = s.vendo("vo")
	pose = ["sentada", "pe", "cama"][s.rnd.randi_range(0, 2)]
	var cabem := ["pe", "sentada", "cama"].filter(func(p): return not s.db.por_id[POSES[p]].lugar.any(func(l): return l != "ela" and s.ocupado("vo", l)))
	if not cabem.is_empty() and not cabem.has(pose):               # a cadeira voou, ou há mais alguém no quarto: ela fica onde a imagem dela cabe
		pose = cabem[0]
	sai = s.t + (extra if extra > 0.0 else s.rnd.randf_range(s.cfg.ela_quarto[0], s.cfg.ela_quarto[1]))
	olhada = 0.0


func visivel_em(s: NightSim) -> String:
	return comodo if solta and not escondida and not _volta and s.t < s.t_escolha and not _tomado(s, comodo) else ""


## Uma cena toma o cômodo inteiro (o velório, o quarto de 1979) e já tem gente nela: enquanto dura, Ela não aparece ali.
func _tomado(s: NightSim, c: String) -> bool:
	return s.na_sala(c).any(func(a): return String(a.def.lugar[0]).begins_with("tudo_"))


func passo(s: NightSim, dt: float) -> void:
	if not solta or s.t >= s.t_escolha:
		return
	if _volta and not s.vendo("vo"):
		_volta = false
	var vista := s.vendo(comodo) and not escondida
	olhada = olhada + dt if vista else 0.0
	if vista or s.lavadores.limpando(comodo) or s.t < sai:
		return
	if _vai == "":
		_vai = _proximo(s)
	if (s.vendo(_vai) or s.lavadores.limpando(_vai) or not _cabe(s, _vai)) and s.t < sai + TIMIDA:
		return
	anda(s)


## Para onde ela vai daqui (25% de chance de desviar para o quarto do Davi ou a cozinha). Cômodo sem a imagem dela não serve: segue adiante.
func _proximo(s: NightSim, so_onde_cabe := false) -> String:
	var p: String = CAMINHO[comodo]
	var desvio: String = {"corredor": "davi", "sala": "cozinha"}.get(comodo, "")
	if desvio != "" and s.rnd.randf() < 0.25 and _cabe(s, desvio):
		p = desvio
	while p != "guarita" and not (_cabe(s, p) if so_onde_cabe else s.db.tem_ela(p)):
		p = CAMINHO[p]
	return p


## Existe a imagem dela ali, e nada do que está no cômodo se mistura com ela.
func _cabe(s: NightSim, c: String) -> bool:
	if c == "guarita":
		return true
	var nao: Array = s.db.comodos[c].get("ela_nao", [])
	return s.db.tem_ela(c) and not _tomado(s, c) and not s.na_sala(c).any(func(a): return nao.has(a.id)) and not Portas.mexidas(s, c).any(func(a): return nao.has(Portas.lado(a.def, c)[2]))


## Ela está à vista nesse cômodo, e a imagem dela se mistura com a desta porta? v = [cômodo, lugares, imagem]
func estorva(s: NightSim, v: Array) -> bool:
	if visivel_em(s) != v[0]:
		return false
	return s.db.por_id[POSES[pose]].lugar.any(func(l): return v[1].has(l)) if comodo == "vo" else s.db.comodos[comodo].get("ela_nao", []).has(v[2])


## Muda de cômodo.
func anda(s: NightSim) -> void:
	var p: String = _vai if _vai != "" and _cabe(s, _vai) else _proximo(s, true)      # esperou e o cômodo continua cheio: segue adiante
	_vai = ""
	n += 1
	ponto = n
	if comodo != "vo":                                              # quem reportou enquanto ela estava ali viu certo: achar só o chão molhado não é erro
		s.roteiro.relances.append({"comodo": comodo, "ini": desde, "fim": s.t})
	desde = s.t
	if p == "guarita":
		s.cerco.empurra(s, 2, 45.0, true)
		s.avisa("ela_no_vidro")
		_no_quarto(s)
		return
	comodo = p
	sai = s.t + s.rnd.randf_range(s.cfg.ela_comodo[0], s.cfg.ela_comodo[1])
	s.avisa("ela_andou", {"comodo": p})


func levada(s: NightSim) -> void:
	_no_quarto(s)


func fora_do_quarto() -> bool:
	return solta and comodo != "vo" and not escondida
