class_name Chega
extends RefCounted
## Quem percebe você se mexe de verdade na imagem. Ela entorta o pescoço, se inclina, vem andando aos trancos e estica o corpo até a lente. Não há quadro
## novo nenhum: é o recorte exato da pessoa (tools/blender/recorte.py) entortado entre duas pontas, a cabeça e os pés, por shaders/chega.gdshaderinc.

const ASP := 0.5625
const PERTO := 0.72                        # quanto do caminho até a lente o corpo faz; o resto é o rosto, já no vidro
const MAIOR := 3.4                         # a cabeça cresce no máximo este tanto: além disso a imagem vira borrão
const MIUDO := 0.13                       # da cabeça aos pés, menos do que isto da largura da imagem é pequeno demais para só esticar
const SO_CABECA := 0.063                  # menos do que isto da cabeça ao fim do corpo: é uma cabeça solta
const PARADAS := ["davi_olho", "davi_janela", "jar_maos_canteiro", "coz_rosto_janela", "cor_buraco", "davi_mao", "davi_maos_cama", "davi_roupas_pes", "davi_boca_cama", "sot_berco_mao", "sot_marimbondo", "sot_poltrona", "por_emparedado", "por_panela", "por_empurra", "frente_lavadores", "frente_espiam", "frente_mula"]      # presas à janela, à terra, à cama, à parede, ao móvel ou ao buraco: não saem do lugar, só o resto da imagem se fecha
const INTEIRAS := ["frente_comprida", "frente_no_poste", "frente_moca_pneu", "frente_roda", "gua_van", "sala_pendente", "sala_jornal", "sala_boi", "coz_padeiro", "coz_gemeas", "coz_mesa_levanta", "vo_mosquiteiro", "vo_cama_cheia", "vo_comprida", "vo_costas_papel", "vo_rosa_morta", "vo_pano_respira", "vo_olavo_desce", "cor_teto", "cor_ponte", "cor_meninas", "cor_noiva", "davi_debaixo", "davi_mascaras", "davi_reza", "davi_montado", "por_sapo", "por_pesca", "por_guardados"]      # atrás de grade ou de vidro, de cabeça para baixo ou sem corpo: torcido, viraria um retalho
const GIRO := [0.62, 0.95]                 # quanto o pescoço entorta (radianos): além do que um pescoço vivo vai


## Parado, e de repente avança um pedaço.
static func trancos(x: float, n: float) -> float:
	x = clampf(x, 0.0, 1.0) * n
	return (floorf(x) + smoothstep(0.60, 1.0, x - floorf(x))) / n


## O momento de quem percebeu: [quanto o pescoço já entortou, quanto do caminho até a lente já fez, quanto ainda aparece], tudo de 0 a 1.
static func momento(fase: int, u: float) -> Array:
	match fase:
		0:
			return [0.14 * smoothstep(0.45, 1.0, u), 0.0, 1.0]
		1:
			return [0.14 + 0.86 * trancos(u / 0.75, 3.0), 0.30 * trancos((u - 0.50) / 0.50, 2.0), 1.0]
		2:
			return [1.0, 0.30 + 0.48 * trancos(u, 5.0), 1.0]
	return [1.0, 0.78 + 0.22 * smoothstep(0.0, 0.07, u), 1.0 - smoothstep(0.045, 0.085, u)]      # some do cômodo no mesmo instante em que o rosto chega ao vidro


## Quem se mexe entre os que estão na imagem: o que está percebendo você agora; sem nenhum, o que já chegou mais perto. −1: ninguém.
static func qual(anoms: Array) -> int:
	var melhor := -1
	var nota := 0.0
	for i in anoms.size():
		var q: Array = anoms[i].get("encara", [])
		if q.is_empty():
			continue
		var n: float = float(q[0]) + float(q[1]) * 0.5 + (4.0 if anoms[i].get("eu", false) else 0.0)
		if n > nota:
			nota = n
			melhor = i
	return melhor


## Tudo o que o shader precisa, ou vazio se ela ainda não se mexeu. sem = o que faz cada um entortar para um lado; ir = câmera no infravermelho.
static func pose(placa: Placas, g: Dictionary, fase: int, u: float, t: float, sem: int, ir := false, id := "") -> Dictionary:
	if g.is_empty() or id in PARADAS:
		return {}
	var m := momento(fase, u)
	if m[0] < 0.004 and m[1] < 0.004:
		return {}
	var acaso := float(posmod(sem * 37 + 11, 101)) / 100.0
	var lado := 1.0 if posmod(sem, 2) == 0 else -1.0
	var h0 := Vector2(g.cab[0], g.cab[1])
	var f0 := Vector2(g.fim[0], g.fim[1])
	var c := Vector3(g.c3[0], g.c3[1], g.c3[2])
	var cam := Vector3(placa.cab.cam.pos[0], placa.cab.cam.pos[1], placa.cab.cam.pos[2])
	var anda: float = float(g.get("ate", 0.0)) * smoothstep(0.0, 1.0, clampf(m[1] / 0.55, 0.0, 1.0))      # primeiro vem pelo chão
	var estica: float = float(g.get("vem", PERTO)) * smoothstep(0.42 if anda > 0.0 else 0.0, 1.0, m[1])      # e depois o corpo se estica até a lente
	var ida := Vector3(cam.x - c.x, cam.y - c.y, 0.0) * anda
	var perto := c + ida
	var z0 := placa.longe([c.x, c.y, c.z])
	var pouco := clampf(MIUDO / maxf(((h0 - f0) * Vector2(1.0, ASP)).length(), 0.02), 1.0, 2.7) - 1.0      # cabeça sem corpo (na gaiola, na caixa) não tem o que esticar: incha
	var cresce := minf(z0 / maxf(placa.longe([perto.x, perto.y, perto.z]) * (1.0 - estica), 0.05) + pouco * (0.30 * smoothstep(0.0, 0.14, m[0]) + 1.5 * smoothstep(0.0, 0.8, m[1])), MAIOR * (1.0 + 0.15 * pouco))
	var h1 := placa.na_tela([perto.x, perto.y, perto.z]) + (h0 - placa.na_tela([c.x, c.y, c.z]))
	h1 += (Vector2(0.5, 0.42) - h1) * (0.05 * m[0] * (1.0 - estica) + 0.60 * estica)                      # se inclina para o meio da imagem
	var f1 := f0
	var pes := 1.0
	if anda > 0.0:
		var p0 := [g.pe[0], g.pe[1], g.pe[2]]
		var p1 := [g.pe[0] + ida.x, g.pe[1] + ida.y, g.pe[2]]
		pes = clampf(placa.longe(p0) / maxf(placa.longe(p1), 0.3), 1.0, 2.6)
		f1 = f0 + placa.na_tela(p1) - placa.na_tela(p0) if placa.longe(p1) > 0.3 else f0 + Vector2(0.0, 0.6)
	var treme := 0.05 * sin(t * 31.0) * smoothstep(0.80, 0.95, sin(t * 1.9 + acaso * 6.0)) if fase >= 1 else 0.0      # um espasmo curto, de vez em quando
	var giro: float = lado * lerpf(GIRO[0], GIRO[1], acaso) * float(m[0]) * (1.0 - 0.45 * estica) + treme
	var k := Vector2(1.0, ASP)
	var pesc := Vector2(g.pesc[0], g.pesc[1]) if g.has("pesc") else Vector2.ZERO
	var tam := ((h0 - pesc) * k).length() if g.has("pesc") else 0.0
	if ((h0 - f0) * k).length() < SO_CABECA or id in INTEIRAS:                          # sem tronco não há o que entortar: cresce inteira, inclinando devagar
		f0 = h0 + Vector2(0.0, 0.08) / k
		f1 = h1 + Vector2(0.0, 0.08 * cresce).rotated(giro * 0.45) / k
		pes = cresce
		giro = 0.0
		tam = 0.0
	var ol: Array = g.get("olhos", [])
	var o := Vector4(ol[0][0], ol[0][1] * ASP, ol[-1][0], ol[-1][1] * ASP) if not ol.is_empty() else Vector4(-9, -9, -9, -9)
	return {"vai_h": Vector4(h0.x, h0.y * ASP, h1.x, h1.y * ASP), "vai_f": Vector4(f0.x, f0.y * ASP, f1.x, f1.y * ASP), "vai_s": Vector4(1.0, cresce, pes, m[2]),
		"vai_p": Vector4(pesc.x, pesc.y * ASP, tam, giro), "vai_o": o,
		"vai_b": Vector4(0.0 if ol.is_empty() else smoothstep(0.25, 0.9, m[1]) * (0.9 if ir else 0.35), float(g.cab[2]) * 0.10, 0.42 * smoothstep(0.0, 0.25, anda), clampf(sqrt(cresce), 1.0, 1.5) if ir else 1.0)}


## O mesmo caminho para quem só a câmera fantasma mostra: não pisa no chão, então vem inteira. r = retângulo na imagem, dist = a que distância está.
## Devolve [retângulo, distância, giro da cabeça, quanto aparece].
static func paira(r: Array, dist: float, fase: int, u: float, t: float, sem: int) -> Array:
	var m := momento(fase, u)
	var vem: float = PERTO * smoothstep(0.0, 1.0, m[1])
	var s := minf(1.0 / (1.0 - vem), MAIOR)
	var alvo := Vector2(0.5, 0.40)
	var cab := Vector2((r[0] + r[2]) * 0.5, lerpf(r[1], r[3], 0.10))
	var h1 := cab.lerp(alvo, 0.75 * vem)
	var acaso := float(posmod(sem * 37 + 11, 101)) / 100.0
	var treme := 0.05 * sin(t * 31.0) * smoothstep(0.80, 0.95, sin(t * 1.9 + acaso * 6.0)) if fase >= 1 else 0.0
	return [[h1.x + (r[0] - cab.x) * s, h1.y + (r[1] - cab.y) * s, h1.x + (r[2] - cab.x) * s, h1.y + (r[3] - cab.y) * s], dist * (1.0 - vem) if vem > 0.0 else dist,
		(1.0 if posmod(sem, 2) == 0 else -1.0) * lerpf(GIRO[0], GIRO[1], acaso) * float(m[0]) * 0.9 + treme, m[2]]
