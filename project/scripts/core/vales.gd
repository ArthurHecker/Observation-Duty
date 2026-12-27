class_name Vales
extends RefCounted
## O pagamento do Véu. Vencer uma noite ou um plantão curto dá vales; perder dá um consolo pelas horas aguentadas. Os vales se trocam no Almoxarifado por
## material (data/upgrades.json): cada linha tem quatro peças pequenas e, no fim, um poder que só ela tem.


## Quanto vale este fim de turno: {turno, nota, regras, extra, total}. d: {venceu, noite, cobertura, pesadelo, letra, horas (aguentadas), regras (vales das que foram guardadas)}
static func conta(tab: Dictionary, d: Dictionary) -> Dictionary:
	if not d.venceu:
		var c := mini(int(tab.consolo_max), int(float(d.horas) * float(tab.por_hora)))
		return {"turno": c, "nota": 0, "regras": 0, "extra": 0, "total": c, "consolo": true}
	var curto := int(d.get("cobertura", 0)) > 0
	var turno := int(tab.cobertura[str(int(d.cobertura))]) if curto else int(tab.noite[str(int(d.noite))])
	var nota := int(tab["nota_curta" if curto else "nota"].get(String(d.letra), 0))
	var regras := int(d.get("regras", 0))
	if curto:
		regras = ceili(regras / 2.0)
	var soma := turno + nota + regras
	var extra := roundi(soma * (float(tab.pesadelo) - 1.0)) if d.get("pesadelo", false) else 0
	return {"turno": turno, "nota": nota, "regras": regras, "extra": extra, "total": soma + extra, "consolo": false}


static func linha(db: Dados, id: String) -> Dictionary:
	for l in db.melhorias.linhas:
		if l.id == id:
			return l
	return {}


## O preço do próximo nível da linha; 0 = a linha acabou.
static func preco(db: Dados, tem: Dictionary, id: String) -> int:
	var n := int(tem.get(id, 0))
	return int(db.melhorias.custo[n]) if n < linha(db, id).get("niveis", []).size() else 0


static func pode(db: Dados, perfil: Dictionary, id: String) -> bool:
	var p := preco(db, perfil.get("melhorias", {}), id)
	return p > 0 and int(perfil.get("vales", 0)) >= p


## Troca vales pelo próximo nível da linha. Devolve o nível novo; 0 = não dava.
static func troca(db: Dados, perfil: Dictionary, id: String) -> int:
	if not pode(db, perfil, id):
		return 0
	var m: Dictionary = perfil.get("melhorias", {})
	perfil["vales"] = int(perfil.vales) - preco(db, m, id)
	m[id] = int(m.get(id, 0)) + 1
	perfil["melhorias"] = m
	return m[id]


## Que plantões curtos já estão abertos: 1 depois do treino, 2 e 3 depois de vencer a noite de mesmo tamanho, 4 no fim da história.
static func aberto(perfil: Dictionary, n: int) -> bool:
	var fim: bool = perfil.get("finais", []).any(func(f): return f in ["transferencia", "lavado", "olhos"])
	match n:
		1: return bool(perfil.get("tutorial", false)) or int(perfil.get("noite", 1)) > 1 or fim
		2: return int(perfil.get("noite", 1)) > 1 or fim
		3: return int(perfil.get("noite", 1)) > 2 or fim
	return fim
