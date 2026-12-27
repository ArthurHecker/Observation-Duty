class_name Cerco
extends RefCounted
## Ela, do lado de fora: cada coisa errada na casa é um passo a mais na direção da guarita. No vidro, corre o tempo que resta.
## É só pela janela que se sabe quanto falta resolver.

const VIDRO := 5
const VALOR := [0.0, 20.0, 38.0, 55.0, 72.0, 80.0]
var passo := 0                             # 0 ninguém | 1 fim da rua | 2 debaixo do poste | 3 portão | 4 a três passos | 5 no vidro
var tempo := 0.0                           # há quantos segundos ela está no vidro
var maior := 0                             # o mais perto que ela chegou nesta noite
var extras: Array = []                     # regra quebrada: passos a mais por um tempo, [{p, ate}]
var limite := 30.0
var _prox := 0.0
var _medido := -1.0


func inicia(s: NightSim) -> void:
	_mede(s)


## O tempo que ela leva para entrar: o da noite, mais o que você comprou ou ganhou.
func _mede(s: NightSim) -> void:
	if limite != _medido and _medido > 0.0:                         # um teste fixou outro número
		return
	limite = maxf(8.0, float(s.cfg.cerco.vidro_seg) * s.efe.x("vidro_x") + s.efe.soma("vidro"))
	_medido = limite


func alvo(s: NightSim) -> int:
	var n: int = s.contam() + s.regra.a_mais(s) + (1 if s.ela.fora_do_quarto() else 0)
	var base := 0
	for q in s._pela_hora(s.cfg.cerco.passos, s.t):                # com quantas coisas erradas ela chega a cada passo, a esta hora
		base += 1 if n >= int(q) else 0
	var p := base
	for q in extras:
		p += int(q.p)
	if base < VIDRO and not extras.any(func(q): return int(q.p) >= VIDRO):      # regra quebrada a chama para perto; quem a põe no vidro é coisa errada na casa
		p = mini(p, VIDRO - 1)
	if s.cfg.cerco.has("teto"):                                    # na primeira noite, até as três, ela não passa do poste: podia ser alguém na rua
		p = mini(p, int(s._pela_hora(s.cfg.cerco.teto, s.t)[0]))
	return clampi(p, 0, VIDRO)


## Quanto falta para acabar, de 0 a 100: sons, cor da guarita e tremor da lâmpada saem daqui.
func valor() -> float:
	return VALOR[passo] + (20.0 * clampf(tempo / limite, 0.0, 1.0) if passo == VIDRO else 0.0)


func anda(s: NightSim, dt: float) -> void:
	extras = extras.filter(func(q): return s.t < q.ate)
	_mede(s)
	var a := alvo(s)
	if a != passo and s.t >= _prox:
		_vai(s, passo + signi(a - passo))
	if passo == VIDRO:
		var c: Dictionary = s.cfg.cerco
		tempo += dt * (1.0 if s.guarita.radio else float(c.sem_radio)) * (float(c.nelson) if s.guarita.nelson == "dentro" else 1.0)
	else:
		tempo = maxf(0.0, tempo - dt * 0.5)                        # quem escapou por pouco volta com pouco tempo


func _vai(s: NightSim, para: int) -> void:
	var de := passo
	passo = para
	maior = maxi(maior, passo)
	_prox = s.t + (float(s.cfg.cerco.vem) * s.efe.x("vem") if para > de else float(s.cfg.cerco.volta) * s.efe.x("volta"))
	s.avisa("ela_perto", {"de": de, "para": para})


## Regra quebrada. "ja" = ela aparece no lugar novo na mesma hora, sem andar.
func empurra(s: NightSim, passos: int, seg: float, ja := false) -> void:
	extras.append({"p": passos, "ate": s.t + seg})
	if ja and alvo(s) > passo:
		_vai(s, alvo(s))


func entrou() -> bool:
	return tempo >= limite
