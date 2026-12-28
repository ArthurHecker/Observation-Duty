class_name Escuta
extends RefCounted
## A caixa do Doze. Varre as estações sem parar, e entre uma e outra quem morreu na casa fala. Num cômodo com alguém de casa (core/moradores.gd) sai um pedaço da
## história dele; nos outros, de vez em quando, o nome de um cômodo onde tem coisa errada. Quem escuta demais é escutado: Ela vem pelo som.

## Quantas frases cada um tem (textos ESC_<PESSOA>_<n>, sons v_esc_<pessoa>_<n>).
const FRASES := {"avo": 6, "rosa": 5, "olavo": 4, "joaquim": 3, "menina": 4, "doze": 3, "luto": 2}
const POR_NOITE := 3                       # frases novas de cada um por noite: a história não sai toda de uma vez

var fome := 0.0                            # 0 a 1: o quanto já ouviram você ouvindo
var prox := INF                            # quando sai a próxima voz
var ditas := {}                            # nesta noite: pessoa → quantas
var ouvidas: Array = []                    # as que você já conhece, de todas as noites
var dica_em := 0.0
var rnd := RandomNumberGenerator.new()
var _c := ""


func inicia(s: NightSim, ja: Array) -> void:
	rnd.seed = hash([s.semente, s.noite, s.cobertura, "escuta"])
	ouvidas = ja.duplicate()


func passo(s: NightSim) -> void:
	if not s.ligadas.get("caixa", false) or s.lado != "monitor" or not s.sinal(s.camera) or s.guarita.queda:
		fome = maxf(0.0, fome - NightSim.DT / float(s.cfg.escuta.passa))
		prox = INF
		return
	if prox == INF or _c != s.camera:
		_c = s.camera
		prox = s.t + rnd.randf_range(2.4, 4.2)
	fome += NightSim.DT / float(s.cfg.escuta.demais)
	if fome >= 1.0:                                                 # ela seguiu o som: a caixa se cala e ela dá um passo
		fome = 0.35
		s.ligadas["caixa"] = false
		s.cerco.empurra(s, 1, 40.0)
		s.avisa("escutam", {"i": rnd.randi_range(1, 3)})
	elif s.t >= prox:
		_fala(s)


func _fala(s: NightSim) -> void:
	var q := quem(s, _c)
	if q != "" and int(ditas.get(q, 0)) < POR_NOITE:
		for i in FRASES[q]:
			var id := "ESC_%s_%d" % [q.to_upper(), i + 1]
			if not ouvidas.has(id):
				ouvidas.append(id)
				ditas[q] = int(ditas.get(q, 0)) + 1
				prox = s.t + rnd.randf_range(9.0, 13.0)
				s.avisa("escuta", {"id": id, "quem": q, "c": _c, "nova": true})
				return
	if s.t >= dica_em:
		var l := s.ativas.filter(func(a): return a.conta and a.comodo != _c and s.cameras.has(a.comodo) and s.tem_com_que_ver(a.def))
		if not l.is_empty():
			dica_em = s.t + float(s.cfg.escuta.dica)
			prox = s.t + rnd.randf_range(9.0, 12.0)
			s.avisa("escuta_lugar", {"c": l[rnd.randi_range(0, l.size() - 1)].comodo})
			return
	if q != "" and rnd.randf() < 0.4:                                # quem já disse tudo repete
		prox = s.t + rnd.randf_range(9.0, 13.0)
		s.avisa("escuta", {"id": "ESC_%s_%d" % [q.to_upper(), rnd.randi_range(1, FRASES[q])], "quem": q, "c": _c, "nova": false})
		return
	prox = s.t + rnd.randf_range(4.5, 8.0)
	s.avisa("escuta_nada", {"i": rnd.randi_range(0, 3)})


## Quem está neste cômodo para ser ouvido, ou "". Quando a equipe está ali, quem fala é o Olavo.
static func quem(s: NightSim, c: String) -> String:
	if s.lavadores.limpando(c) or s.lavadores.posicoes(s).any(func(p): return p.comodo == c):
		return "olavo"
	var l := Moradores.em(s, c)
	if l.is_empty():
		return ""
	var gente: Array = l[0].gente
	var p: String = gente[int(s.t / 40.0) % gente.size()]
	return p if FRASES.has(p) else ""
