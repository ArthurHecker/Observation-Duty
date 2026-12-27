class_name Demora
extends RefCounted
## Quanto tempo cada coisa ficou na casa até você apontar, em palavras: "Ficou 6 minutos atrás da cortina." São minutos de verdade, e não os do relógio da casa.

const VIVOS := ["presenca", "corpo", "fantasma", "invasor", "sombra", "aparicao"]


static func _tr(k: String) -> String:
	return TranslationServer.translate(k)


static func tempo(seg: float) -> String:
	if seg < 75.0:
		var s := maxi(5, roundi(seg / 5.0) * 5)
		return _tr("L_SEG") % s if s != 60 else _tr("L_MIN_1")
	if seg < 105.0:
		return _tr("L_MIN_E_MEIO_1")
	return _tr("L_MIN_N") % roundi(seg / 60.0)


static func curto(seg: float) -> String:
	return _tr("L_SEG_CURTO") % maxi(5, roundi(seg / 5.0) * 5) if seg < 90.0 else _tr("L_MIN_CURTO") % roundi(seg / 60.0)


## O lugar, como se fala: a frase dele, se houver; senão, a do cômodo.
static func onde(l: Dictionary) -> String:
	var lugar := String(l.get("lugar", ""))
	for k in ["ONDE_%s_V" % lugar if VIVOS.has(l.get("tipo", "")) else "", "ONDE_" + lugar if lugar != "" else "", "ONDE_C_" + String(l.comodo)]:
		if k != "" and _tr(k) != k:
			return _tr(k)
	return ""


static func frase(l: Dictionary) -> String:
	if not l.has("ficou"):
		return ""
	var t := _tr("L_FICOU") % [tempo(float(l.ficou)), onde(l)]
	var v := int(l.get("visitas", 0))
	if v > 0:
		t += " " + (_tr("L_VEZES_1") if v == 1 else _tr("L_VEZES_N") % v)
	return t


## A linha do laudo que mais demorou a ser vista ({} = nenhuma).
static func pior(laudos: Array) -> Dictionary:
	var m := {}
	for l in laudos:
		if l.has("ficou") and (m.is_empty() or float(l.ficou) > float(m.ficou)):
			m = l
	return m
