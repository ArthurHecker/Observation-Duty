class_name Encara
extends RefCounted
## Quem você olha por muito tempo percebe. Fantasma, corpo, vulto: todos aguentam alguns segundos de olhar. Depois se mexem, chegam mais perto,
## encostam na lente. Quem insiste não volta. Desviar o olhar acalma, mas quem já chegou perto continua perto até ser reportado.

const LONGE := 0                           # as fases: parado | se mexeu | chegou perto | na lente
const MEXE := 1
const PERTO := 2
const LENTE := 3
var olhando := {}                          # quem está percebendo você agora, na câmera aberta: {n, id, fase, u (0 a 1 até a próxima), quebra}
var _tab: Array = []                       # segundos de olhar para cada fase, e para morrer
var _dela := {"olho": 0.0, "fase": 0, "topo": 0, "pressa": 1.0}      # Ela, quando anda pela casa na última noite
var _onde := ""
var _calma := 1.0                          # quantas vezes mais tempo elas aguentam hoje (café, atestado, melhoria)


func inicia(s: NightSim) -> void:
	_tab = s.cfg.encara.fases.map(func(x): return float(x))


## Esta aparição percebe quem olha para ela? (data/anomalies.json, "encara": 1 pode matar; 2 é gente viva, que quebra a câmera)
static func percebe(d: Dictionary) -> int:
	return int(d.get("encara", 0))


## Dá para ver isto agora na tela? Fantasma, só com a câmera dele. O que é da sua cabeça também percebe você.
func _a_vista(s: NightSim, a: Dictionary) -> bool:
	if not s.vendo(a.comodo) or not s.sinal(a.comodo) or s.fora_do_ar(a.comodo):
		return false
	if s.db.visuais.get(a.id, {}).get("tipo", "") == "fantasma":
		return s.ligadas.get("fant", false)
	return true


## gente: um ladrão, que volta ao que fazia quando ninguém está olhando; os outros, uma vez perto, ficam perto.
func _anda(s: NightSim, q: Dictionary, vista: bool, dt: float, gente := false) -> int:
	if vista:
		q.olho += dt * q.pressa / _calma
	else:
		q.olho = maxf(q.olho - dt * q.pressa * float(s.cfg.encara.esquece), _tab[1] * 0.75 if q.topo >= PERTO and not gente else 0.0)
	var f := 0
	for i in 3:
		if q.olho >= _tab[i]:
			f = i + 1
	if not vista and f == LENTE:                                   # você desviou: a lente fica livre, e ela, bem perto
		f = PERTO
	if q.topo >= PERTO and not gente:
		f = maxi(f, PERTO)
	q.topo = maxi(q.topo, f)
	var antes: int = q.fase
	q.fase = f
	if f == LONGE:
		q.erase("em")
	elif not q.has("em"):
		q["em"] = s.t                                              # o que ela fazia para aqui: daqui em diante, só olha para você
	return f if f > antes else -1


func passo(s: NightSim, dt: float) -> void:
	olhando = {}
	if s.t >= s.t_escolha:
		return
	_calma = s.efe.x("encara")
	for a in s.ativas:
		if percebe(a.def) == 0:
			continue
		if not a.has("olho"):
			a.merge({"olho": 0.0, "fase": 0, "topo": 0, "pressa": s.rnd.randf_range(0.85, 1.2)})
		var vista := _a_vista(s, a)
		if not vista and a.olho <= 0.0:
			continue
		var f := _anda(s, a, vista and (percebe(a.def) != 2 or not Ladroes.figuras(s, a.comodo).is_empty()), dt, percebe(a.def) == 2)
		if f > 0:
			s.avisa("encara", {"n": a.n, "id": a.id, "comodo": a.comodo, "fase": f, "gente": percebe(a.def) == 2})
		if vista:
			_conta(a, a.n, a.id, percebe(a.def))
		if acabou(s, a):
			return
	_ela(s, dt)


func _conta(q: Dictionary, n: int, id: String, tipo: int) -> void:
	if q.olho > olhando.get("olho", 0.0):
		olhando = {"n": n, "id": id, "fase": int(q.fase), "olho": q.olho, "u": quanto(q), "quebra": tipo == 2}


## Passou do limite: a coisa atravessa a lente. Gente viva só arrebenta a câmera.
func acabou(s: NightSim, a: Dictionary) -> bool:
	if a.olho < _tab[3]:
		return false
	if percebe(a.def) == 2:
		a.olho = 0.0
		a.fase = 0
		a.topo = 0
		s.apaga_camera(a.comodo, true)
		return false
	s.causa = "encarou"
	s.quem_matou = a.id
	s._fim("contaminado")
	return true


## Na última noite Ela anda pela casa: também não gosta (ou gosta demais) de ser encarada.
func _ela(s: NightSim, dt: float) -> void:
	var c := s.ela.visivel_em(s)
	if c != _onde:
		_onde = c
		_dela = {"olho": 0.0, "fase": 0, "topo": 0, "pressa": 1.0}
	if c == "":
		return
	var vista := s.vendo(c) and s.sinal(c) and not s.fora_do_ar(c)
	var f := _anda(s, _dela, vista, dt)
	if f > 0:
		s.avisa("encara", {"n": 0, "id": "ela_anda", "comodo": c, "fase": f, "gente": false})
		s.cerco.empurra(s, 1, 25.0)
	if vista:
		_conta(_dela, 0, "ela_anda", 1)
		if _dela.olho >= _tab[3]:
			s.causa = "encarou"
			s.quem_matou = "ela_anda"
			s._fim("contaminado")


func dela() -> Dictionary:
	return _dela


## Quem percebeu você e vem andando para nesta distância da câmera (l = onde estava, em metros): perto o bastante para dar medo, sem ficar um gigante na imagem.
static func para_em(l: float) -> float:
	return minf(l, maxf(l / 1.35, 2.4))


## De 0 a 1, quanto falta para a próxima fase deste que percebeu.
func quanto(q: Dictionary) -> float:
	var i := clampi(int(q.get("fase", 0)), 0, 3)
	var de: float = 0.0 if i == 0 else _tab[i - 1]
	return clampf((float(q.get("olho", 0.0)) - de) / maxf(_tab[i] - de, 0.1), 0.0, 1.0)


## Já saiu do lugar e está perto da lente? O alfinete vale então onde ela está agora (data/regioes.json guarda os dois lugares).
static func chegou(q: Dictionary) -> bool:
	return int(q.get("fase", 0)) >= PERTO
