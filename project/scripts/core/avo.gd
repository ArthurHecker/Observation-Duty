class_name Avo
extends RefCounted
## O segredo do quarto da avó. Uma vez ou outra, bem rara, a Albertina está parada na frente da lente da câmera do quarto, sem som nenhum. Quem fica um segundo
## olhando dorme, e sonha o que ela viu (ui/jogo/sonho.gd). Não é ocorrência: não se reporta e não conta. Quando você acorda, não há ninguém ali.

const OLHA := 1.0                          # segundos olhando até o sono vir
const FICA := 80.0                         # quanto ela espera. Se você não olhar, vai embora, e nesta noite não volta
const CHANCE := 0.40                       # por noite, para quem nunca sonhou; depois, é quase nunca
const DE_NOVO := 0.08

var em := INF                              # quando ela vem (INF: esta noite, não)
var ate := -1.0
var visto := 0.0


func inicia(s: NightSim, ja: bool) -> void:
	var r := RandomNumberGenerator.new()                             # sorteio à parte: não muda a ordem do resto da noite
	r.seed = hash([s.semente, "avo", s.noite])
	if s.noite < 2 or s.cobertura > 0 or not s.cameras.has("vo") or r.randf() >= (DE_NOVO if ja else CHANCE):
		return
	em = s.hora_s("%02d:%02d" % [r.randi_range(1, 4), r.randi_range(0, 59)])


func aqui(s: NightSim, c: String) -> bool:
	return c == "vo" and ate >= 0.0 and s.t < ate


func passo(s: NightSim, dt: float) -> void:
	if s.t < em or s.acabou != "" or s.busca_em < INF or s.t_escolha < INF:
		return
	if ate < 0.0:                                                  # chega com a câmera do quarto fechada, e com o quarto sem mais ninguém
		if not s.vendo("vo") and s.ela.visivel_em(s) != "vo" and s.lavadores.na_van(s) and not s.lavadores.limpando("vo"):
			ate = s.t + FICA
		return
	if s.t >= ate:
		em = INF
	elif s.vendo("vo"):
		visto += dt
		if visto >= OLHA:
			em = INF
			ate = -1.0
			s.avisa("sonho")
