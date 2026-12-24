class_name Guarita
extends RefCounted
## O que acontece em volta de você: rádio, telefone, interfone, quadro de luz e as regras do Manual.

var radio := true
var voz := {}                              # {id, ini, fim, evidencia}
var gravando := 0.0
var toque := {}                            # telefone: {ini, vezes, falso}
var ligacao := false                       # no ouvido
var liga_em := INF                         # a segunda ligação (regra 5)
var delirio_ate := -1.0
var visita := {}                           # interfone: {id, ini, fim, aberto, feitas}
var portao_marcas := false
var queda := false
var queda_t := 0.0
var ordem: Array = []
var ligados: Array = []
var prox_batida := INF
var batidas := 0
var rosto := false
var outro := {}                            # alguém na sua cadeira: {ini, dura, visto}
var vazia := {}                            # a cadeira vazia: {ini, dura, visto}
var chapeu_em := INF                       # quando o chapéu dele aparece na grade
var nelson := ""                           # "" | dentro | fora
var encarou := false
var escuro_passos := 0                     # no escuro ela anda: um passo a cada tanto


func voz_ativa() -> bool:
	return not voz.is_empty() and radio


## O que chama ela para mais perto: deixar a voz falando no rádio e encarar quando ela está fora do quarto.
func _atrai(s: NightSim) -> void:
	if voz_ativa() and s.t - float(voz.ini) > 6.0 + 9.0 * int(voz.get("passos", 0)):
		voz["passos"] = int(voz.get("passos", 0)) + 1
		s.cerco.empurra(s, 1, 40.0)
	var encara: bool = s.ela.solta and s.vendo(s.ela.comodo) and s.ela.olhada > 6.0 and s.ela.comodo != "vo"
	if encara and not encarou:
		s.cerco.empurra(s, 1, 25.0)
		s.avisa("encarou")
	encarou = encara


func passo(s: NightSim, dt: float) -> void:
	_atrai(s)
	if not voz.is_empty():
		if s.t >= float(voz.fim):
			s.avisa("voz_acaba", {"voz": voz.id})
			voz = {}
		elif gravando > 0.0 and radio and voz.get("evidencia", "") != "":
			gravando += dt
			if gravando > float(s.cfg.segurar_registro):
				s.registra(voz.evidencia)
				gravando = 0.0
	if s.t >= liga_em:
		liga_em = INF
		toque = {"ini": s.t, "vezes": 8, "falso": true}
		s.avisa("telefone", {"vezes": 8, "falso": true})
	if not toque.is_empty() and s.t > float(toque.ini) + 3.0 * float(toque.vezes):
		s.avisa("telefone_para")
		if toque.get("depois", false):
			liga_em = s.t + 25.0
		toque = {}
	if not visita.is_empty() and s.t >= float(visita.fim):
		decide(s, "ignorar")
	if queda:
		queda_t += dt
		if s.t >= prox_batida:
			batidas += 1
			prox_batida = s.t + s.rnd.randf_range(2.0, 3.0)
			s.avisa("batida", {"forca": minf(1.0, 0.25 + batidas * 0.07)})
		if queda_t > 14.0 * (escuro_passos + 1) and escuro_passos < 3:
			escuro_passos += 1
			s.cerco.empurra(s, 1, 45.0)
		if queda_t > 35.0 and not rosto:
			rosto = true
			s.avisa("rosto_vidro")
	for q in [outro, vazia]:
		if q.is_empty():
			continue
		if q.visto < 0.0 and s.vendo("guarita"):
			q.visto = s.t
			s.avisa("guarita_estranha", {"qual": q.qual})
	if not outro.is_empty() and ((outro.visto >= 0.0 and s.t > outro.visto + outro.dura) or s.t > outro.ini + 60.0):
		outro = {}
		s.avisa("outro_some")
	if not vazia.is_empty() and ((vazia.visto >= 0.0 and s.t > vazia.visto + vazia.dura) or s.t > vazia.ini + 40.0):
		vazia = {}


func liga_radio(s: NightSim, on: bool) -> void:
	if radio == on:
		return
	radio = on
	gravando = 0.0
	s.avisa("radio", {"on": on})
	if not on and not voz.is_empty():
		s.avisa("voz_acaba", {"voz": voz.id})
		voz = {}


func fala_radio(s: NightSim, id: String, dura: float, evid := "") -> void:
	if not radio:
		if evid == "":
			return
		radio = true                                                # este quer ser ouvido: o rádio liga sozinho
		s.avisa("radio", {"on": true, "sozinho": true})
	voz = {"id": id, "ini": s.t, "fim": s.t + dura, "evidencia": evid}
	s.avisa("voz", {"voz": id, "dura": dura})


func atende(s: NightSim) -> void:
	if toque.is_empty():
		return
	var falso: bool = toque.get("falso", false)
	toque = {}
	ligacao = true
	if falso:
		s.cerco.empurra(s, 1, 45.0)
		delirio_ate = s.t + 30.0
		s.quebrou.append(5)
	s.avisa("atendeu", {"falso": falso})


func chama_interfone(s: NightSim, id: String) -> void:
	visita = {"id": id, "ini": s.t, "fim": s.t + float(s.db.visitantes.comum.tempo), "aberto": false, "espiou": false, "feitas": []}
	s.avisa("interfone", {"visita": id})


## Largou o interfone para olhar a CAM 1. Quem está lá fora espera: uma vez por visita, dá tempo de ver e voltar.
func espia(s: NightSim) -> void:
	if not visita.is_empty() and not visita.espiou:
		visita.espiou = true
		visita.fim = maxf(visita.fim, s.t + float(s.db.visitantes.comum.espiar))


func abre_interfone(s: NightSim) -> void:
	if not visita.is_empty() and not visita.aberto:
		visita.aberto = true
		visita.fim = s.t + float(s.db.visitantes.comum.tempo)
		s.avisa("interfone_aberto", {"visita": visita.id})


func pergunta(s: NightSim, k: String) -> bool:
	if visita.is_empty() or visita.feitas.has(k) or visita.feitas.size() >= int(s.db.visitantes.comum.perguntas_max):
		return false
	visita.feitas.append(k)
	visita.fim = maxf(visita.fim, s.t + 9.0)
	s.avisa("resposta", {"visita": visita.id, "pergunta": k})
	return true


func decide(s: NightSim, oque: String) -> void:
	if visita.is_empty():
		return
	var id: String = visita.id
	var v: Dictionary = s.db.visitantes[id]
	var abriu := oque == "abrir"
	visita = {}
	var r: Dictionary = v.abrir if abriu else v.nao_abrir
	if r.has("passos"):
		s.cerco.empurra(s, int(r.passos), 60.0)
	if r.has("anomalia"):
		s.nasce_id(r.anomalia)
	if r.has("marcas"):
		portao_marcas = true
	if r.has("arquivo"):
		s.arquivo.append(r.arquivo)
	if id == "nelson_2":
		nelson = "dentro" if abriu else "fora"
		chapeu_em = s.t + float(v.nao_abrir.get("chapeu", 35))
	if abriu and not v.gente:
		s.quebrou.append(3)
	s.avisa("visita_fim", {"visita": id, "decisao": oque, "abriu": abriu, "gente": v.gente, "batidas": int(r.get("batidas", 0)), "fala": r.get("fala", "")})


func apaga(s: NightSim) -> void:
	queda = true
	queda_t = 0.0
	batidas = 0
	escuro_passos = 0
	rosto = false
	ligados = []
	ordem = [1, 2, 3, 4, 5]
	for i in range(4, 0, -1):
		var j := s.rnd.randi_range(0, i)
		var x: int = ordem[i]
		ordem[i] = ordem[j]
		ordem[j] = x
	prox_batida = s.t + 3.5
	s.avisa("queda")


func disjuntor(s: NightSim, i: int) -> String:
	if not queda or ligados.has(i):
		return "nada"
	if ordem[ligados.size()] != i:
		ligados = []
		s.avisa("disjuntor", {"i": i, "ok": false})
		return "errou"
	ligados.append(i)
	s.avisa("disjuntor", {"i": i, "ok": true})
	if ligados.size() == 5:
		queda = false
		prox_batida = INF
		s.avisa("luz_volta", {"dura": queda_t})
		s.nascem(2)
		return "volta"
	return "ok"
