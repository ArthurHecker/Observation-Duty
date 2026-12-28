"""Rodada 8: quem vem à porta e o que cada um muda, o plantão curto, o Almoxarifado e as regras de uma noite só. gera_dados.py junta isto aos outros dados.
Os textos de tudo o que está aqui ficam em textos_r8.txt."""

# ── visitas ──
# abrir: o que acontece se você abre o portão (core/visitas.gd). gente: é uma pessoa de verdade. cobre=False: só nas suas noites, não no plantão curto.
def v(gente, rosto, cam0, perguntas, abrir=None, nao=None, **k):
    d = {"gente": gente, "rosto": rosto, "perguntas": perguntas.split(), "abrir": abrir or {}, "nao_abrir": nao or {}, **k}
    if cam0: d["cam0"] = "gua_visita_" + cam0
    return d


por = lambda dura, **de: {"dura": dura, "de": de}
VISITAS = {
    "nelson_1": v(True, "nelson", "nelson", "QUEM QUER DOCUMENTO", {"efeito": por(240, encara=1.35)}, cobre=False),
    "nelson_2": v(True, "nelson_medo", "nelson", "QUEM JANELA", {"arquivo": "NELSON_VIVO", "avisa": True}, {"arquivo": "NELSON_CHAPEU", "chapeu": 35}, cobre=False),
    "padeiro": v(True, "padeiro", "padeiro", "QUEM QUER MORREU", {"passos": -1, "calma": 50}),
    "onze": v(True, "onze", "onze", "QUEM CRACHA ADEMAR", {"passos": -1, "efeito": por(0, vidro=8)}, cobre=False),
    "coveiro": v(True, "coveiro", "coveiro", "QUEM QUER ENTERRO MEDO", {"gratis": 3}),
    "medico": v(True, "medico", "medico", "QUEM QUER ATESTADO OLHOS", {"efeito": por(180, encara=3)}),
    "eletricista": v(True, "eletricista", "eletricista", "QUEM QUER RELOGIO DOCUMENTO", {"efeito": por(0, sem_queda=1, bateria=1.5)}),
    "padre": v(True, "padre", "padre", "QUEM QUER CASA ANTES", {"efeito": por(0, radio_manso=1, vem=1.6)}),
    "motorista": v(True, "motorista", "motorista", "QUEM QUER QUATRO MEDO", {"efeito": por(300, ritmo=0.72)}),
    "carteiro": v(True, "carteiro", "carteiro", "QUEM QUER CARTAS HORA", {"repete": [["dica", 70, 3, 5]]}),
    "cracha_azul": v(False, "cracha", "cracha", "QUEM CRACHA ADEMAR", {"passos": 1, "anomalia": "sala_cracha_azul", "fala": "ADEMAR_PORTAO", "cancela": True, "efeito": por(120, fila=-2)}, mente=True, cobre=False),
    "davi_voz": v(False, "davi", "", "MAE ANOS QUER", {"passos": 2, "marcas": "maos_pequenas", "repete": [["troca", 45, 4, 20]]}, {"batidas": 3}),
    "moca": v(False, "moca", "moca", "QUEM CARRO QUER", {"passos": 1, "batidas": 3, "ocupa": 25}),
    "celia_porta": v(False, "celia_porta", "celia", "QUEM DAVI QUER", {"passos": 1, "anomalia": "sala_porta_frente", "fala": "ADEMAR_PORTAO", "repete": [["porta", 9, 2, 12]]}, cobre=False),
    "jair": v(False, "jair", "jair", "QUEM CRACHA ADEMAR QUER", {"passos": 1, "efeito": por(240, engana=0.17)}),
    "voce": v(False, "voce", "voce", "QUEM CRACHA QUER DENTRO", {"passos": 1, "repete": [["chama", 55, 3, 15]]}, cobre=False),
    "olavo": v(False, "olavo", "olavo", "QUEM QUER ALCAPAO QUANDO", {"repete": [["fora", 90, 3, 12]]}),
    "cantores": v(False, "cantores", "cantores", "QUEM QUER MAE CANTA", {"passos": 1, "seg": 180, "avisa": True}),
    "censo": v(False, "censo", "censo", "QUEM QUER QUANTOS ROSTO", {"efeito": por(180, intervalo=0.62)}),
    "flores": v(False, "flores", "flores", "QUEM MANDOU QUER", {"repete": [["queda", 1, 1, 9]]}),
    "trouxa": v(False, "trouxa", "trouxa", "QUEM QUER BEBE HOSPITAL", {"efeito": por(180, encara=0.6), "repete": [["corpo", 1, 1, 14]]}),
    "auditor": v(False, "auditor", "auditor", "QUEM CRACHA QUER CAPUZ", {"efeito": por(240, ritmo=1.35, trabalho=1.25)}),
    "comum": {"tempo": 25, "perguntas_max": 3, "espiar": 15}}
# quem, em que noites, de que hora a que hora, peso, e a janela da Noite 1 (nunca antes das três)
CHEGADAS = [("coveiro", (1, 2), ("00:30", "05:10"), 1.2), ("motorista", (1, 2, 3), ("00:40", "05:10"), 1.1), ("carteiro", (1, 2, 3), ("00:30", "04:40"), 1.1), ("eletricista", (2, 3), ("00:25", "04:00"), 1.2), ("medico", (2, 3), ("00:40", "05:00"), 1.3),
            ("padre", (2, 3), ("00:40", "04:40"), 1.3), ("jair", (2, 3), ("00:30", "05:10"), 1.4), ("voce", (2, 3), ("01:20", "05:10"), 1.2), ("olavo", (2, 3), ("00:30", "05:00"), 1.2), ("cantores", (1, 2, 3), ("00:30", "05:10"), 1.2),
            ("censo", (1, 2, 3), ("00:30", "05:00"), 1.2), ("flores", (1, 2, 3), ("00:50", "05:00"), 1.1), ("trouxa", (2, 3), ("00:50", "05:10"), 1.2), ("auditor", (2, 3), ("00:30", "05:00"), 1.1)]
VISITAS_POR_NOITE = {"1": [2, 3], "2": [3, 5], "3": [3, 5]}

# ── plantão curto: das três às seis, em 15 minutos, numa das quatro noites em que o posto ficou sem dono ──
COBERTURA = {
    "comum": {"comeca": 3, "calma": [26, 36], "decora": 55, "vazio": 70, "ela_anda": False, "regras": [1, 1], "vivo_de": 0.1,
              "sorteio": {"hora333": [0, 1], "roubo": [0, 1], "visita": [1, 2], "voz": [1, 2], "telefone": [0, 1], "grande": [0, 1], "cena": [1, 1], "natural": [1, 2], "som": [2, 3], "truque": [1, 2], "fantasma": [1, 2], "camera": [0, 1]}},
    "1": {"noite": 1, "data": "18-12-1998", "ferramentas": ["fant"], "ao_vivo": [2, 3], "marcas": 7, "ritmo": [0.66, 0.82]},
    "2": {"noite": 2, "data": "19-12-1998", "regras": [1, 2], "ao_vivo": [3, 4], "marcas": 6, "ferramentas": ["fant", "mic", "caixa"], "ritmo": [0.74, 0.90]},
    "3": {"noite": 3, "data": "20-12-1998", "regras": [2, 2], "ao_vivo": [5, 6], "marcas": 6, "ferramentas": ["fant", "mic", "caixa", "term"], "ritmo": [0.76, 0.92]},
    "4": {"noite": 3, "data": "21-12-1998", "regras": [2, 3], "ao_vivo": [5, 6], "marcas": 6, "ferramentas": ["fant", "mic", "caixa", "term"], "alucinacao": 2, "ritmo": [0.74, 0.90], "cerco": {"vidro_seg": 30}}}
REGRAS_POR_NOITE = {"1": [1, 1], "2": [2, 2], "3": [2, 3]}

# ── vales: quanto se ganha (core/vales.gd) ──
VALES = {"noite": {"1": 35, "2": 42, "3": 50}, "nota": {"S": 15, "A": 10, "B": 6, "C": 3, "D": 0}, "pesadelo": 1.5, "por_hora": 1.5, "consolo_max": 8,
         "cobertura": {"1": 14, "2": 20, "3": 27, "4": 40}, "nota_curta": {"S": 7, "A": 5, "B": 3, "C": 1, "D": 0}}

# ── Almoxarifado: cinco linhas, cinco passos, e um poder no fim de cada uma ──
MELHORIAS = {"custo": [8, 14, 22, 32, 50], "vales": VALES, "linhas": [
    {"id": "olho", "icone": "olho", "niveis": [{"encara": 1.08}, {"bateria": 1.25}, {"encara": 1.10}, {"raio": 1.12}, {"poder": "varredura"}]},
    {"id": "equipe", "icone": "presenca", "niveis": [{"ritmo": 0.94}, {"trabalho": 0.90}, {"fila": 1}, {"ritmo": 0.92}, {"poder": "sirene"}]},
    {"id": "porta", "icone": "guarita", "niveis": [{"vidro": 2}, {"volta": 0.7}, {"vidro": 3}, {"perdoa_regra": 1}, {"poder": "tranca"}]},
    {"id": "nervo", "icone": "luz", "niveis": [{"perdoa_hora": 1}, {"disjuntor": 1}, {"aluc": 1.6}, {"bloqueio": 0.5}, {"poder": "folego"}]},
    {"id": "escuta", "icone": "mic", "niveis": [{"interfone": 10, "perguntas": 1}, {"bom": 1.25}, {"mau": 0.5}, {"ouve": 1}, {"poder": "doze"}]}],
    "poderes": {"varredura": {"recarga": 240, "dura": 7}, "sirene": {"recarga": 300}, "folego": {"recarga": 420, "dura": 20}, "tranca": {"dura": 40}, "doze": {"cada": 150, "velha": 40}}}

# ── só por hoje ──
# tipo: o que se confere (core/regra_noite.gd). v: o que se sorteia: c (câmera), horas (janela de tantas horas cheias), ate (tarefa, tantas horas depois do começo), n, seg, par, tipo, onde.
# grupo: duas com a mesma etiqueta não vêm juntas. efe: o que muda nas contas. traz: mais acontecimentos daquele grupo. marca: [[o quê, quantas vezes]], em horas sorteadas. paga: vales.
REGRAS = []
def r(id, tipo, grupo, noites=(1, 2, 3), paga=5, **k): REGRAS.append({"id": id, "tipo": tipo, "grupo": grupo.split(), "noites": list(noites), "paga": paga, **k})
D3 = (2, 3)
r("proibida", "nao_olha", "camera", v={"c": "*", "horas": 1}, peso=1.4)
r("de_hora", "olha_hora", "camera", v={"c": "*"})
r("piscar", "demora", "camera olho", v={"seg": {"1": 20, "2": 16, "3": 14}}, paga=6)
r("pular", "vizinhas", "ordem", v={})
r("voltar", "volta", "ordem", v={})
r("primeira", "primeira", "hora", v={"c": "*"})
r("espelho", "vira_hora", "hora", v={"onde": "guarita", "seg": 30})
r("badalada", "vira_hora", "hora janela", v={"onde": "janela", "seg": 30})
r("pares", "pares", "camera", D3, v={"par": 0, "horas": 1}); r("impares", "pares", "camera", D3, v={"par": 1, "horas": 1})
r("olho_nu", "sem_ferramenta", "ferramenta", D3, v={"horas": 1}); r("silencio", "sem_mic", "ferramenta", D3, v={}, ferramenta="mic", paga=3)
r("rua", "janela_hora", "janela", v={}); r("cortina", "janela_nunca", "janela", v={"horas": 1}); r("so_uma", "janela_max", "janela", v={"n": 1})
r("reza", "radio_off", "radio", v={"horas": 1}); r("ouvir", "radio_ouve", "radio", v={}, efe={"radio_manso": 1}, traz={"voz": [3, 4]})
r("telefone", "telefone", "telefone", v={}, efe={"telefone_bom": 1}, marca=[["telefone", 2]])
r("portao", "ninguem", "visita", v={}, traz={"visita": [3, 4]}); r("primeiro", "primeiro", "visita", v={}, traz={"visita": [2, 4]}, paga=8)
r("nome", "sem_nome", "pergunta", v={}, traz={"visita": [2, 4]}); r("conferir", "confere", "pergunta", v={}, traz={"visita": [2, 4]}, peso=1.4)
r("dela", "dela", "reporte", v={"c": "*"}); r("dobro", "dobro", "reporte", v={"c": "*"}, paga=3)
r("corpo", "corpo", "reporte", D3, v={"seg": {"1": 120, "2": 100, "3": 90}}, paga=7)
r("um_por_vez", "um_por_vez", "fila", v={}, efe={"ritmo": 0.75}); r("movimento", "minimo", "fila", v={"n": {"1": 1, "2": 2, "3": 2}}); r("economia", "maximo", "fila", v={"n": {"1": 5, "2": 7, "3": 9}}, efe={"trabalho": 0.75}); r("revezar", "nao_repete", "fila", v={})
r("faxina", "resolve", "reporte", v={"c": "*", "ate": [3, 4], "n": {"1": 2, "2": 2, "3": 3}}, paga=8, peso=1.3)
r("portas", "normal", "normal", v={"tipo": "abertura"}); r("luzes", "normal", "normal", v={"tipo": "luz"}); r("aparelhos", "normal", "normal", v={"tipo": "aparelho"}); r("retratos", "normal", "normal", v={"tipo": "imagem"})
r("contar", "van", "equipe", v={"seg": 25}, paga=8); r("licenca", "licenca", "ordem", v={"c": ["vo"]}, paga=8)
r("oferenda", "casa_limpa", "reporte", D3, v={"seg": {"1": 90, "2": 60, "3": 45}}, paga=6)
r("brava", "mod", "equipe", paga=3, efe={"ritmo": 0.7, "erro_x": 2}); r("ladroes", "mod", "roubo", D3, paga=4, efe={"intervalo": 1.2}, traz={"roubo": [2, 3]})
r("quieta", "mod", "ela", paga=5, efe={"intervalo": 1.3, "vem": 0.5, "vidro": -5}); r("finados", "mod", "fantasma", D3, paga=3, efe={"sem_gasto": 1}, traz={"fantasma": [5, 6]})
r("fila", "mod", "visita", D3, paga=4, traz={"visita": [5, 6]}); r("enxergam", "mod", "olho", paga=5, efe={"encara": 0.55, "intervalo": 1.15})
r("cegos", "radio_off", "radio olho", paga=6, v={}, efe={"encara": 4})
r("apagao", "mod", "luz", D3, paga=5, marca=[["queda", 2]]); r("fita_velha", "mod", "camera_fora", paga=3, marca=[["fora", 3]])
r("sal", "mod", "fila", paga=3, efe={"trabalho": 0.5, "fila": -3}); r("sono", "mod", "delirio", D3, paga=4, efe={"delira": 1, "aluc": 0.45})
