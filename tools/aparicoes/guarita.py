#!/usr/bin/env python3
"""As páginas do que acontece na guarita (Aparicoes/0_guarita): quase nada se reporta, mas tem o que fazer.
    python3 tools/aparicoes/guarita.py fotos [id …]     tira as fotos pela tela do jogo (build/aparicoes_guarita/<id>.png)
    python3 tools/aparicoes/guarita.py paginas          monta as páginas"""
import json, os, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

R = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")); FOTOS = os.path.join(R, "build", "aparicoes_guarita"); SAI = os.path.join(R, "Aparicoes", "0_guarita")
PERFIL = {"tutorial": True, "prologo": True, "aviso": True}
CAM0 = "vai:guarita+chega:true+!legenda+!espera:%s"
INTER = "vira:mesa+!ev:%s+!espera:0.8+gua.toca:interfone+!espera:2.2+!legenda"
# id, título, o que é, noites, o que fazer, noite da foto (3.09 = noite 3, sorteio 9), comandos da foto (tests/foto.gd)
P = [
    ("janela", "Ela na janela da guarita", "É ela que mede a casa: quanto mais coisa errada nos cômodos, mais perto ela chega. No último passo ela encosta no vidro e bate.", "1, 2, 3",
     ["Olhe pela janela de vez em quando", "Se ela estiver perto, volte ao monitor e procure o que mudou", "Cada acerto faz ela recuar", "Com ela no vidro, você tem poucos segundos"], 2, None),
    ("atras", "Ela atrás de você", "Quando ela chega ao vidro, a CAM 0 mostra o que está às suas costas.", "1, 2, 3", ["Não dá para reportar", "Volte às outras câmeras e aponte o que estiver errado", "Ela só vai embora quando a casa melhora"], 2,
     "!legenda+cerco:5:0.8+vai:guarita+chega:true+!espera:9"),
    ("outro", "Outra pessoa na sua cadeira", "A CAM 0 mostra alguém sentado no seu lugar. Não é você.", "1, 2, 3", ["Não se vire: não abra a janela nem a mesa", "Fique no monitor até a pessoa sumir (uns 15 segundos)", "Quem se vira dá de cara com ela no vidro"], 2, "!ev:outro+" + CAM0 % 1.5),
    ("vazia", "A sua cadeira vazia", "A CAM 0 mostra a guarita sem ninguém. Você continua sentado nela.", "1, 2, 3", ["Não precisa fazer nada", "Passa sozinho em alguns segundos"], 2, "!ev:vazia+" + CAM0 % 1.5),
    ("doze", "O Doze de guarda", "Com a câmera fantasma ligada na CAM 0, na Noite 3, o vigia que sumiu está de pé atrás de você.", "3", ["Não faz mal: ele está do seu lado", "Aparece depois da 1 hora, só na câmera fantasma"], 3.09, "!hora:01:20+" + CAM0 % 0.5 + "+_ferramenta:fant+!espera:4"),
    ("nelson_1", "Seu Nelson, o vizinho", "Mora em frente há quarenta anos. É gente de verdade e veio avisar.", "1", ["Tanto faz abrir ou não", "As respostas dele contam o que viu na janela do quarto da Vó"], 1, INTER % "nelson_1"),
    ("nelson_2", "Seu Nelson, apavorado", "O mesmo vizinho, na última noite, pedindo para entrar. É gente de verdade.", "3", ["Abra: ele se salva e segura a porta", "Se não abrir, o chapéu dele aparece na grade"], 3, INTER % "nelson_2"),
    ("cracha", "O homem do crachá azul", "Diz que é o supervisor. O Manual manda abrir para ele, e é mentira. Na foto do crachá ele está de costas.", "2, 3", ["Peça o crachá e olhe bem a foto", "Não abra", "Se abrir, ela dá um passo e ele aparece na Sala (aponte nele)"], 2, INTER % "cracha"),
    ("davi_voz", "A voz do Davi", "Parece o neto, mas ele está dormindo em casa. Isso só usa a voz e o rosto dele.", "2, 3", ["Não abra", "Se abrir, ela dá dois passos", "Se não abrir, bate três vezes e vai embora"], 2, INTER % "davi_voz"),
    ("padeiro", "Tião, o padeiro", "Entrega o pão que Dona Albertina deixou pago. É gente de verdade.", "1, 2", ["Pode abrir: gente viva no portão faz ela recuar um pouco"], 1, INTER % "padeiro"),
    ("moca", "Marta, a moça do carro", "Diz que o carro quebrou. Não tem carro nenhum atrás dela.", "1, 2, 3", ["Pergunte do carro", "Não abra: se abrir, ela dá um passo e batem no vidro"], 2, INTER % "moca"),
    ("celia_porta", "Célia no portão", "Diz que é a filha, mas não sabe quem é o Davi, que é filho da Célia.", "2, 3", ["Pergunte do Davi", "Não abra: se abrir, a porta da Sala se escancara e ela dá um passo"], 2, INTER % "celia_porta"),
    ("onze", "A Onze", "Agente da Véu, como você. Largou o posto. O crachá é o 11 e a foto está de costas.", "3", ["Pode abrir: ela é viva e avisa como terminar a última noite", "Guarde o que ela diz sobre o nascer do sol"], 3, INTER % "onze"),
    ("coveiro", "Anselmo, o coveiro", "Enterrou a Dona Albertina três vezes: a terra abria por dentro. Veio devolver a pá do Olavo. É gente de verdade.", "1, 2", ["Pode abrir: três chamados à toa não vão contar contra você", "Pergunte do enterro"], 2, INTER % "vis_coveiro"),
    ("medico", "Doutor Amadeu", "Assinou os três óbitos desta casa, os três às 03:33. É gente de verdade.", "2, 3", ["Pode abrir: por 3 minutos dá para olhar os mortos por bem mais tempo"], 2, INTER % "vis_medico"),
    ("eletricista", "Valdir, da companhia de luz", "O relógio de luz desta casa anda para trás desde 1975. É gente de verdade.", "2, 3", ["Pode abrir: a luz não cai mais nesta noite, e as baterias rendem"], 2, INTER % "vis_eletricista"),
    ("padre", "Padre Olímpio", "Mostrou ao Véu a primeira casa, em 1961, e nunca entrou nesta. É gente de verdade.", "2, 3", ["Pode abrir: as vozes do rádio deixam de fazer mal nesta noite"], 2, INTER % "vis_padre"),
    ("motorista", "Lourival, motorista da van", "Leva quatro Lavadores, e a van pesa por cinco. É gente de verdade.", "1, 2, 3", ["Pode abrir: por 5 minutos as equipes chegam mais depressa"], 2, INTER % "vis_motorista"),
    ("carteiro", "Geraldo, o carteiro", "Traz as 22 cartas da Célia para a mãe. Voltaram todas. É gente de verdade.", "1, 2, 3", ["Pode abrir: ele avisa três vezes onde tem coisa parada"], 2, INTER % "vis_carteiro"),
    ("jair", "Jair, o Doze, no portão", "Quer terminar o turno: faltam dez minutos desde o dia 17. Já não é gente.", "2, 3", ["Peça o crachá: a foto é da sua cadeira, vazia", "Não abra: ele senta com você, e por 4 minutos você passa a se enganar"], 2, INTER % "vis_jair"),
    ("voce", "Você, morto, no portão", "É o corpo do Treze, com o seu crachá sujo de terra. A voz pede para sentar na sua cadeira, só até clarear.", "2, 3", ["Não abra", "Se abrir, ela dá um passo, alguém chama do seu lado e aparece um corpo na casa"], 2, INTER % "vis_voce"),
    ("olavo", "Olavo, o marceneiro", "Veio pregar a tábua que falta no alçapão. Morreu em 1975.", "2, 3", ["Não abra: ele começa a pregar pelas câmeras, e três saem do ar, uma por uma"], 2, INTER % "vis_olavo"),
    ("cantores", "As crianças que cantam", "São desta rua, mas a rua era outra. Cantam a música da caixinha.", "1, 2, 3", ["Não abra: elas cantam por 3 minutos, e ela ouve"], 2, INTER % "vis_cantores"),
    ("censo", "O recenseador", "Quer saber quantas pessoas moram na casa. Pela ficha, nenhuma. Pelas janelas, nove.", "1, 2, 3", ["Pergunte do rosto", "Não abra: por 3 minutos a casa muda mais depressa"], 2, INTER % "vis_censo"),
    ("flores", "A coroa de flores", "Não tem ninguém segurando. O seu número está escrito na fita.", "1, 2, 3", ["Não abra: a luz cai"], 2, INTER % "vis_flores"),
    ("trouxa", "A mulher da trouxa", "É a Rosa, com o que ela entregou em 1927. Pede que você segure a criança.", "2, 3", ["Não abra: por 3 minutos os olhares pesam mais, e aparece um corpo na casa"], 2, INTER % "vis_trouxa"),
    ("auditor", "A auditoria", "Diz que é do Véu. O crachá está em branco, e aquilo não é um capuz.", "2, 3", ["Não abra: por 4 minutos as equipes ficam lentas"], 2, INTER % "vis_auditor"),
    ("visita", "Quem tocou, visto pela CAM 0", "Quem chamou está na porta da guarita, atrás de você, e a câmera mostra se é gente.", "1, 2, 3", ["Tocou? Olhe a CAM 0 antes de responder", "Não tem ninguém, ou não parece gente? Não abra"], 1, "vai:guarita+!legenda+!ev:padeiro+!espera:1.5"),
    ("telefone", "O telefone toca três vezes e para", "Regra 5 do Manual: a próxima ligação não é de ninguém vivo.", "1, 2, 3", ["Não atenda a ligação seguinte", "Se atender, ela dá um passo"], 2, "vira:mesa+!ev:tel+!legenda+!espera:1"),
    ("recado", "Recado da Célia", "A filha liga e deixa um recado na secretária.", "1, 2, 3", ["Só escutar: é parte da história"], 1, "vira:mesa+!legenda+!ev:celia_1+!espera:1.6"),
    ("voz", "Uma voz no rádio", "Reza, uma lista de nomes, ou alguém chamando o Treze.", "1, 2, 3", ["Vá à mesa e desligue o rádio", "Depois de 6 segundos de voz, ela dá um passo"], 2, "vira:mesa+!legenda+!ev:treze+!espera:1.6"),
    ("voz_doze", "A voz do Doze no rádio", "Esta é diferente: é o vigia que sumiu, e o que ele diz é uma das 12 evidências.", "2", ["Não desligue", "Segure o rádio até gravar"], 2, "vira:mesa+!legenda+!ev:DOZE+!espera:1.6"),
    ("queda", "Queda de luz", "Tudo apaga, as câmeras caem e começam as batidas. No escuro ela anda.", "1, 2, 3", ["Vá à mesa e abra o quadro de luz", "Ligue as cinco chaves na ordem escrita na tampa", "Errou? Comece de novo", "Quando a luz volta, a casa mudou"], 2, "!ev:queda+vira:mesa+!espera:1+gua.toca:quadro+!espera:1.2"),
    ("bandido", "O ladrão no seu vidro", "Eram dois. A casa pegou um, e o outro vem bater no seu vidro, pedindo para entrar.", "2, 3", ["Antes disso: aponte o ladrão, em qualquer câmera, e a polícia vem", "Se ele já está no vidro, não há o que fazer"], 2, "!ev:roubo_teto+!legenda+!roubo:casa+vira:janela+!espera:9.3"),
    ("troca", "O monitor troca de câmera sozinho", "Ninguém mexeu. Ele para num cômodo onde tem alguma coisa errada.", "1, 2, 3", ["Procure ali: é uma pista de graça"], 2, "vai:sala+!legenda+!ev:troca+!espera:0.9"),
    ("chuvisco", "Todas as câmeras chiam", "O sinal some por dois ou três segundos.", "1, 2, 3", ["Quando voltar, olhe de novo: mudou alguma coisa na câmera que você estava vendo"], 2, "vai:sala+!legenda+!ev:chuvisco+!espera:0.5"),
    ("morta", "A hora morta", "As câmeras apagam por alguns segundos, às vezes às 03:33.", "1, 2, 3", ["Espere voltar", "Passe por todos os cômodos: uma ou duas coisas mudaram"], 2, "vai:vo+!legenda+!ev:cochilo+!espera:1.5"),
    ("trava", "O relógio para às 03:33", "O tempo não anda por 15 segundos. É a hora em que ela morreu.", "1, 2, 3", ["Espere: o relógio volta sozinho"], 2, "vai:vo+!hora:03:33+!legenda+!ev:333_trava+!espera:1.2"),
    ("lampada", "A luminária da mesa pisca", "Só para assustar.", "1, 2, 3", ["Não precisa fazer nada"], 2, "vira:mesa+!legenda+!ev:lampada+!espera:0.7"),
    ("caido", "Um Lavador no chão", "Ele passou por uma assombração na Frente, na Sala ou no Corredor, e caiu. A equipe segue com um a menos.", "1, 2, 3", ["Procure nesse cômodo o que derrubou o Lavador", "Reporte: quando a coisa sai, ele levanta e volta para a equipe"], 2, "!legenda+!calma+!hora:02:30+vai:sala+!nasce:sala_corpo_mesa:sala+!cai:sala:2+!espera:3"),
    ("desiste", "Um Lavador que vai embora", "Ele para no meio do caminho, pensa e volta sozinho. Diz que não vale o que pagam.", "1, 2, 3", ["Não dá para impedir", "A equipe trabalha mais devagar até de manhã, então escolha bem os chamados"], 3, "!hora:02:30+!legenda+!calma+vai:frente+sim.reportar:cozinha+!larga:x:1.6+!espera:7"),
    ("cinco", "Saem cinco Lavadores", "Entraram quatro. O quinto fica sentado na van: é o Doze, com o crachá 12 no peito. É uma das 12 evidências.", "3", ["Abra a CAM 1 e dê zoom na van", "Segure o crachá até registrar"], 3, "vai:frente+!legenda+!ev:E11+!anda:60+!espera:1.2+_zoom:3.2:Vector2(0.80, 0.42)+!espera:1.2"),
]
APONTA = {"cracha": "cracha_azul", **{v: v for v in "moca celia_porta jair voce olavo cantores censo flores trouxa auditor".split()}}; NELE = {"moca": "nela", "celia_porta": "nela", "flores": "nela", "trouxa": "nela", "cantores": "nelas"}         # quem não é gente e aparece na CAM 0 pode ser apontado lá
SONS = ["passos no mato", "crianças correndo em volta da guarita", "unhas na madeira", "alguém assobiando a música da caixinha", "passos molhados", "algo arrastado na calçada", "respiração no ouvido", "a madeira estalando", "o portão rangendo", "uma criança chorando na porta", "um sino, longe", "a porta da casa se abrindo", "alguém correndo na rua", "o rádio que se desliga sozinho"]


def fotos(so):
    os.makedirs(FOTOS, exist_ok=True); alb = []; sys.path.insert(0, os.path.join(R, "tools")); import fecha, fcntl
    with open(os.path.join(R, "build", "godot.trava"), "w") as trava:                      # imagem recém-renderizada que o Godot ainda não importou não aparece no jogo, e a foto sairia sem ela
        fcntl.flock(trava, fcntl.LOCK_EX); subprocess.run([fecha.GODOT, "--headless", "--path", "project", "--import"], cwd=R, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    pega = lambda i, n, ch: alb.append({"tela": "jogo", "perfil": PERFIL, "dados": {"noite": int(n), "semente": round(n % 1 * 100) or 5}, "espera": 1.2, "chama": ch, "saida": os.path.join(FOTOS, i + ".png")})
    for i, _, _, _, _, n, ch in P:
        if so and i not in so: continue
        if ch: pega(i, n, ch)
        else: [pega(f"{i}_{k}", n, f"!legenda+vira:janela+cerco:{k}:0.35+!espera:3.2") for k in range(1, 6)]
    for a in range(0, len(alb), 7):
        j = os.path.join(FOTOS, "album.json"); json.dump(alb[a:a + 7], open(j, "w")); subprocess.run([os.path.join(R, "tools", "foto.sh"), "x", "album=" + j], env=dict(os.environ, W="1280", H="720", LIMITE=os.environ.get("LIMITE", "1500")), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); print("fotos", a + len(alb[a:a + 7]), "de", len(alb), flush=True)


def fonte(t, peso=700):
    f = ImageFont.truetype(os.path.join(R, "project", "assets", "fontes", "Inter-Variable.ttf"), t); f.set_variation_by_axes([min(32, max(14, t)), peso]); return f


def quebra(d, tx, f, larg):
    out = [""]
    for p in tx.split():
        n = (out[-1] + " " + p).strip()
        if d.textlength(n, font=f) <= larg: out[-1] = n
        else: out.append(p)
    return out


def bloco(d, x, y, tx, f, larg, cor, passo):
    for l in quebra(d, tx, f, larg): d.text((x, y), l, font=f, fill=cor); y += passo
    return y


def aponta(i):
    """A visita desta página já tem lugar marcado na CAM 0 (data/regioes.json)?"""
    le = lambda n: json.load(open(os.path.join(R, "project", "data", n + ".json"), encoding="utf-8")); return i in APONTA and le("visitors")[APONTA[i]].get("cam0") in le("regioes").get("guarita", {})


def pagina(k, i, tit, que, noites, faz):
    if aponta(i): faz = faz + [f"Ou aponte {NELE.get(i, 'nele')}, na CAM 0: a equipe vem buscar"]
    im = Image.new("RGB", (1600, 900), "#0b0b0c"); d = ImageDraw.Draw(im); claro, cinza, x0 = "#efede8", "#9a9892", 1176
    if i == "janela":                                                                 # os cinco passos lado a lado
        for q in range(5):
            f = Image.open(os.path.join(FOTOS, f"janela_{q + 1}.png")).convert("RGB"); f = f.crop(CORTE).resize((220, 630), Image.LANCZOS); im.paste(f, (28 + q * 225, 28)); d.rounded_rectangle((38 + q * 225, 38, 84 + q * 225, 84), 10, fill="#0b0b0c"); d.text((61 + q * 225, 61), str(q + 1), font=fonte(30), fill=claro, anchor="mm")
    else: im.paste(Image.open(os.path.join(FOTOS, i + ".png")).convert("RGB").resize((1120, 630), Image.LANCZOS), (28, 28))
    d.text((x0, 28), "O que fazer", font=fonte(40), fill=claro); y = 92
    for n, t in enumerate(faz): y = bloco(d, x0, y, f"{n + 1}. {t}" if len(faz) > 1 else t, fonte(27, 650), 396, claro if n == 0 else "#c9c7c1", 35) + 16
    d.rounded_rectangle((x0, y + 10, x0 + 396, y + 82), 28, outline="#55534f", width=2); d.text((x0 + 198, y + 46), "Dá para apontar na CAM 0" if aponta(i) else "Não se reporta", font=fonte(28), fill=cinza, anchor="mm")
    y = bloco(d, 28, 684, tit, fonte(38), 1110, claro, 46) + 4; y = bloco(d, 28, y, que, fonte(27, 500), 1110, "#c9c7c1", 36) + 6; d.text((28, y), ("Noites " if "," in noites else "Noite ") + noites, font=fonte(24, 500), fill=cinza)
    im.save(os.path.join(SAI, f"{k:02d}_{i}.jpg"), quality=86)


CORTE = (604, 20, 849, 720)                                                           # o vão da janela, por onde ela vem


def paginas():
    os.makedirs(SAI, exist_ok=True); n = 0; feitas = {"00_todas.jpg"}
    for i, tit, que, noites, faz, _, ch in P:
        if not os.path.isfile(os.path.join(FOTOS, (i if ch else i + "_5") + ".png")): print("SEM FOTO", i); continue
        n += 1; pagina(n, i, tit, que, noites, faz); feitas.add(f"{n:02d}_{i}.jpg")
    for f in os.listdir(SAI):                                                          # página de numeração antiga não fica para trás
        if f.endswith(".jpg") and f not in feitas: os.remove(os.path.join(SAI, f))
    print(n, "páginas")


if __name__ == "__main__":
    if sys.argv[1] == "fotos": fotos(sys.argv[2:])
    else: paginas()
