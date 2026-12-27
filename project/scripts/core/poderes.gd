class_name Poderes
extends RefCounted
## O fim de cada linha do Almoxarifado: cinco poderes. Três são botões (varredura, sirene, fôlego), com tempo para recarregar; dois agem sozinhos (a tranca de sal,
## uma vez por noite, e o Vigia 12, que sopra uma câmera de vez em quando). Os números estão em data/upgrades.json.

const BOTOES := ["varredura", "sirene", "folego"]
var tem := {}                              # poder → os números dele
var pronto := {}                           # botão → quando pode ser usado de novo
var varre := {}                            # a varredura em curso: {ate, onde: [câmeras]}
var parada_ate := -1.0                     # o fôlego: até aqui a casa não se mexe
var sirene := false                        # o próximo chamado sai com a sirene ligada
var usou_tranca := false
var _doze := 0.0


func inicia(s: NightSim, quais: Array) -> void:
	for k in quais:
		tem[k] = s.db.melhorias.poderes[k]
		pronto[k] = 0.0
	_doze = float(tem.get("doze", {}).get("cada", 0.0)) * 0.6


## Quanto falta para o botão, de 1 (acabou de usar) a 0 (pronto).
func falta(s: NightSim, k: String) -> float:
	return clampf((float(pronto.get(k, 0.0)) - s.t) / maxf(1.0, float(tem.get(k, {}).get("recarga", 1.0))), 0.0, 1.0)


func usa(s: NightSim, k: String) -> bool:
	if not tem.has(k) or not BOTOES.has(k) or s.t < float(pronto[k]) or s.guarita.queda or s.t >= s.t_escolha:
		return false
	var d: Dictionary = tem[k]
	pronto[k] = s.t + float(d.recarga)
	match k:
		"varredura":
			var onde := []
			for c in s.cameras:
				if s.ativas.any(func(a): return a.conta and a.comodo == c) or (s.ela.fora_do_quarto() and s.ela.comodo == c):
					onde.append(c)
			varre = {"ate": s.t + float(d.dura), "onde": onde}
		"sirene":
			sirene = true
		"folego":
			parada_ate = s.t + float(d.dura)
			s.director.prox = maxf(s.director.prox, parada_ate + 3.0)
	s.avisa("poder", {"id": k, "onde": varre.get("onde", []) if k == "varredura" else []})
	return true


func parada(s: NightSim) -> bool:
	return s.t < parada_ate


func passo(s: NightSim) -> void:
	if not varre.is_empty() and s.t >= varre.ate:
		varre = {}
	if tem.has("doze") and s.t >= _doze and s.guarita.radio and not s.evento_em_curso() and s.guarita.voz.is_empty():
		var c := mais_velha(s, float(tem.doze.velha))
		_doze = s.t + (float(tem.doze.cada) if c != "" else 10.0)
		if c != "":
			s.avisa("sopro", {"de": "doze", "comodo": c})


## A câmera em que está há mais tempo a coisa errada que você ainda não apontou ("" = nenhuma com essa idade).
static func mais_velha(s: NightSim, idade := 0.0) -> String:
	var melhor := {}
	for a in s.ativas:
		if a.conta and a.tipo != "invasor" and s.t - a.nasceu >= idade and not s.chamada(a.n) and (melhor.is_empty() or a.nasceu < melhor.nasceu):
			melhor = a
	return melhor.get("comodo", "")


## Ela ia entrar. A tranca de sal segura uma vez.
func segura(s: NightSim) -> bool:
	if not tem.has("tranca") or usou_tranca:
		return false
	usou_tranca = true
	s.cerco.tempo = 0.0
	s.cerco.extras.clear()
	s.cerco.empurra(s, -Cerco.VIDRO, float(tem.tranca.dura))
	s.cerco._vai(s, 0)
	s.avisa("poder", {"id": "tranca", "onde": []})
	return true
