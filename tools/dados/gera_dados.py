#!/usr/bin/env python3
"""Fonte dos dados do jogo: escreve project/data/*.json (cômodos, noites, anomalias, eventos, visitantes, regras, evidências)."""
import json, math, os, sys
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import novas, rodada8 as r8
D = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "project", "data") + os.sep
def grava(nome, obj, linhas=False):
    if linhas and isinstance(obj, list): s="[\n"+",\n".join("\t"+json.dumps(x,ensure_ascii=False) for x in obj)+"\n]\n"
    else: s=json.dumps(obj,ensure_ascii=False,indent="\t")+"\n"
    open(D+nome,"w",encoding="utf-8").write(s)

grava("game.json",{"nome":{"pt_BR":"VIGIA 13","en":"WATCHMAN 13"},"versao":"1.0.0","cor_guarita":True,"vozes":True,"anuncios":False,"marca_na_abertura":False,"modo_teste":True,"fps_camera":30})

# ida: segundos da van até lá. trecho: metros que os Lavadores andam à vista daquela câmera (conferido com paths.json, lá embaixo): o tempo da viagem é
# repartido por ele, para o passo ser o mesmo em todas as câmeras.
com=lambda cam,viz,ida,seg,pai:{"cam":cam,"vizinhos":viz,"ida":ida,"trecho":seg,"pai":pai}
TRECHO={"frente":11.1,"sala":7.6,"corredor":7.2}
grava("rooms.json",{"ordem":["guarita","frente","sala","cozinha","jardim","corredor","banheiro","davi","vo","porao","sotao"],"comodos":{
 "guarita":com(0,["frente"],4,1.6,"van"),"frente":com(1,["sala","guarita"],3,TRECHO["frente"],"van"),"sala":com(2,["frente","corredor","cozinha"],6,TRECHO["sala"],"frente"),
 "cozinha":com(3,["sala","jardim"],8,1.6,"sala"),"corredor":com(5,["sala","vo","davi","banheiro","sotao"],9,TRECHO["corredor"],"sala"),"davi":com(7,["corredor"],11,1.6,"corredor"),
 "vo":com(8,["corredor","porao"],11,1.6,"corredor"),"porao":com(9,["vo"],14,1.6,"vo"),
 "banheiro":com(6,["corredor"],10,1.6,"corredor"),"jardim":com(4,["cozinha"],11,1.6,"cozinha"),"sotao":com(10,["corredor"],13,1.6,"corredor")}})

# Noites. Tabela por hora: [[a partir de que hora, valores…], …]; vale a última linha que já começou.
# cerco: ela, do lado de fora. passos: com quantas coisas erradas ela chega a cada um dos cinco; no vidro (o quinto), vidro_seg segundos. vem/volta: segundos entre um passo e outro.
cerco={"vidro_seg":32,"vem":6,"volta":4,"sem_radio":1.4,"nelson":0.6}
# ocupa: quanto tempo cada acontecimento grande pede só para ele; qualquer/igual: folga entre dois quaisquer e entre dois do mesmo grupo
# respiro: depois de um acontecimento, quanto o sorteio espera para mexer em mais alguma coisa. vazio: o máximo (s) que a casa fica quieta. decora: até quando só muda cômodo que você já olhou.
# ritmo: cada noite sorteia o seu. ondas: a partir de "de", tantas vezes por noite, por tantos segundos, tudo muda bem mais depressa (x vezes o intervalo).
# alivio: quem perde a mesma noite seguida ganha tantos segundos a mais com ela no vidro, por derrota, até tantas derrotas (no Pesadelo, não).
# vivo_de: a partir de que parte da noite uma coisa pode mudar na sua frente. ela_quarto/ela_comodo: quanto ela fica no quarto e em cada cômodo, na última noite.
# escuta: com quantos segundos de escuta seguida ela ouve, quantos de silêncio para esquecer, e o tempo entre um nome de cômodo e outro.
# vultos: a partir de que hora alguém atravessa a casa correndo, de quanto em quanto tempo, e quantas vezes o último cômodo amanhece mexido. mudancas: quantas coisas mudam quando entra quem não era gente.
# encara (cada noite): segundos olhando para a mesma aparição até ela se mexer, chegar perto, encostar na lente e matar. esquece: quanto cada segundo sem olhar desconta.
comum={"cerco":cerco,"folga":{"grande":26,"qualquer":14,"igual":70},"escuta":{"demais":26,"passa":45,"dica":75},"fila_max":4,"por_comodo":[["00:00",2],["03:00",3]],"respiro":[24,38],"calma":[42,58],"decora":130,"vazio":80,"vivo_de":0.14,"ritmo":[0.88,1.14],"ela_quarto":[110,165],"ela_comodo":[50,75],"ajuste":0.15,"alivio":{"seg":6,"max":3},"segurar_registro":3.0,"zoom_evidencia":2.5,"ferramenta_seg":1.5,"passo_volta":1.5,"fant_dura":16,"fant_recarga":24,"fant_minimo":0.25}
HORA=300                                    # segundos por hora do jogo: cada noite dura 30 minutos
encara=lambda *f:{"fases":list(f),"esquece":0.5}
ondas=lambda q,x=0.4,de="03:10":{"quantas":q,"de":de,"dura":[60,90],"x":x}
# (rodada 9: a maior parte do que muda é objeto pequeno; os bichos ficaram raros, e por isso assustam mais)
# intervalo: segundos entre uma coisa e outra. forca: quanto cada uma (leve, estranha, medonha) pesa no sorteio.
# teto (cerco): até onde ela chega, por hora. Na Noite 1, até as 3h, ela não passa do poste.
# sorteio: de cada grupo de acontecimentos, entre tantos e tantos por noite (a lista está mais abaixo)
NOITES={"comum":comum,
 "1":{"data":"22-12-1998","segundos_por_hora":HORA,"vultos":{"de":"03:05","cada":[150,260],"muda":0.4},"mudancas":3,"intervalo":[["00:00",92,124],["03:00",72,96],["05:00",48,66]],"forca":[["00:00",1,0,0],["03:00",0.50,0.32,0.18],["03:33",0.42,0.30,0.28],["05:00",0.35,0.28,0.37]],"mistura":[0.35,0.40,0.25],"ritmo_lavadores":0.9,"trabalho":[8,12],
  "max_ativas":[["00:00",4],["03:00",6],["05:00",8]],"cerco":{**cerco,"vidro_seg":30,"passos":[["00:00",1,2,3,4,5],["03:00",2,3,4,5,6],["05:00",2,3,4,6,7]],"teto":[["00:00",2],["03:00",5]]},"encara":encara(11,19,27,35),"ondas":ondas([1,2],0.45),
  "cameras":["guarita","frente","sala","cozinha","corredor","banheiro","vo"],"ferramentas":["registrar"],"alucinacao":99,"ao_vivo":[2,4],"vivo_de":0.2,"ela_anda":False,"visitantes":True,"evidencias":["E1","E2","E3","E4","E12"],
  "sorteio":{"hora333":[1,1],"evidencia":[2,3],"roubo":[0,1],"visita":[1,2],"voz":[1,3],"telefone":[0,1],"grande":[1,2],"cena":[1,2],"natural":[4,6],"som":[4,6],"truque":[3,4],"recado":[0,1],"conversa":[4,4],"fantasma":[1,2],"historia":[1,2],"camera":[0,1]}},
 "2":{"data":"23-12-1998","segundos_por_hora":HORA,"vultos":{"de":"00:40","cada":[130,230],"muda":0.5},"mudancas":4,"intervalo":[["00:00",75,99],["03:00",58,77],["05:00",39,54]],"forca":[["00:00",0.65,0.25,0.10],["02:00",0.52,0.28,0.20],["03:00",0.42,0.26,0.32]],"mistura":[0.50,0.33,0.17],"ritmo_lavadores":0.95,"trabalho":[8,12],
  "max_ativas":[["00:00",7],["03:00",9],["05:00",12]],"cerco":{**cerco,"vidro_seg":30,"passos":[["00:00",1,2,3,4,5],["03:00",2,3,4,6,7],["05:00",2,3,5,7,9]]},"encara":encara(9,16,23,30),"ondas":ondas([2,3]),
  "cameras":["guarita","frente","sala","cozinha","jardim","corredor","banheiro","davi","vo"],"ferramentas":["registrar","fant","mic","caixa"],"alucinacao":4,"ao_vivo":[6,8],"ela_anda":False,"visitantes":True,"evidencias":["E5","E6","E7","E8","E12"],
  "sorteio":{"hora333":[1,1],"evidencia":[2,3],"roubo":[1,2],"visita":[2,4],"voz":[2,3],"telefone":[0,1],"grande":[2,3],"cena":[2,3],"natural":[3,4],"som":[5,7],"truque":[3,4],"recado":[0,1],"conversa":[4,4],"fantasma":[3,5],"historia":[4,5],"camera":[1,2]}},
 "3":{"data":"24-12-1998","segundos_por_hora":HORA,"vultos":{"de":"00:20","cada":[100,190],"muda":0.5},"mudancas":5,"intervalo":[["00:00",75,101],["01:30",63,85],["03:00",54,73],["05:00",35,49]],"forca":[["00:00",0.58,0.26,0.16],["02:00",0.48,0.28,0.24],["03:00",0.40,0.25,0.35]],"mistura":[0.50,0.33,0.17],"ritmo_lavadores":0.95,"trabalho":[8,12],
  "max_ativas":[["00:00",8],["03:00",12],["05:00",15]],"cerco":{**cerco,"vidro_seg":37,"passos":[["00:00",2,3,4,5,6],["03:00",2,3,5,7,8],["05:00",3,4,6,8,10]]},"encara":encara(8,14,20,26),"ondas":ondas([3,4]),
  "cameras":["guarita","frente","sala","cozinha","jardim","corredor","banheiro","davi","vo","porao","sotao"],"ferramentas":["registrar","fant","mic","caixa","term"],"alucinacao":3,"ao_vivo":[7,10],"ela_anda":True,"visitantes":True,"evidencias":["E9","E10","E11","E12"],"minuto_final":25,
  "sorteio":{"hora333":[1,1],"evidencia":[1,2],"roubo":[1,2],"visita":[1,3],"voz":[2,3],"telefone":[0,1],"grande":[3,4],"cena":[2,3],"natural":[2,3],"som":[5,7],"truque":[2,4],"recado":[0,1],"conversa":[4,4],"fantasma":[3,4],"historia":[5,6],"camera":[1,2]}},
 "pesadelo":{"vidro_x":0.75,"alucinacao":2,"sem_ajuste":True},"cobertura":r8.COBERTURA}
for n in "123": NOITES[n]["sorteio"]["visita"]=r8.VISITAS_POR_NOITE[n]; NOITES[n]["regras"]=r8.REGRAS_POR_NOITE[n]
grava("nights.json",NOITES)

A=[]
def a(id,comodo,tipo,g,noites,lugar,vivo=False,ev=(),evid=None,ferr=None,depois=None,**k):
    d={"id":id,"comodo":comodo,"tipo":tipo,"grav":g,"noites":list(noites),"lugar":lugar if isinstance(lugar,list) else [lugar],"vivo":vivo}
    if ev: d["so_evento"]=list(ev)
    if evid: d["evidencia"]=evid
    if ferr: d["ferramenta"]=ferr
    if depois: d["depois"]=depois
    d.update(k); A.append(d)
T=(1,2,3)
# Frente
a("frente_portao","frente","abertura","M",T,"portao")
a("frente_poste","frente","luz","O",T,"poste")
a("frente_vulto_rua","frente","presenca","S",T,"rua")
a("frente_pegadas","frente","marca","M",T,["caminho","gramado"])
a("frente_janela_acesa","frente","luz","M",T,["janela","caminho"])
a("frente_balanco","frente","movimento","M",(2,3),"balanco",vivo=True)
a("frente_van_vazia","frente","sumico","M",(3,),"van")
a("frente_bandidos","frente","invasor","O",T,"muro",ev=T)
a("frente_anao","frente","movimento","M",T,["anao","gramado"],passos=3)
a("frente_sangue","frente","sangue","O",(2,3),"caminho")
a("frente_cruzes","frente","aparicao","O",T,"gramado")
a("frente_cova","frente","buraco","O",(3,),"gramado")
a("frente_velas","frente","aparicao","O",T,"gramado")
a("frente_pneu","frente","movimento","M",T,["balanco","janela"])
a("frente_banco_alguem","frente","presenca","M",T,"banco_alp")
a("frente_escrito","frente","marca","M",T,"varal")
a("frente_arvore","frente","presenca","M",T,"arvore")
a("frente_varal","frente","presenca","O",T,"varal")
a("frente_farol","frente","luz","O",T,"farol")
a("frente_banco_voa","frente","movimento","O",T,["banco_alp","janela"],flutua=True)
a("frente_botas","frente","aparicao","M",T,"caminho")
a("frente_gatos","frente","aparicao","M",T,"gramado")
a("frente_machado","frente","movimento","S",T,"porta_frente")
# Sala
a("sala_poltrona_camera","sala","movimento","M",T,"poltrona")
a("sala_relogio","sala","aparelho","S",T,"relogio")
a("sala_porta_frente","sala","abertura","O",T,"porta")
a("sala_radio","sala","aparelho","M",T,"radio")
a("sala_cadeira_a_mais","sala","aparicao","M",T,"meio")
a("sala_luz_respira","sala","luz","O",T,"lampada")
a("sala_mulher_sofa","sala","presenca","M",T,["sofa","meio","mesinha"])
a("sala_croche","sala","sumico","S",T,["sofa","mesinha"])
a("sala_retratos","sala","imagem","M",(2,3),"retratos")
a("sala_louca","sala","movimento","M",(2,3),"cristaleira")
a("sala_livro_visitas","sala","aparicao","M",(1,),"mesinha",ev=(1,),evid="E2")
a("sala_velorio","sala","interferencia","O",(3,),["tudo_sala","meio","sofa","poltrona"])
# Cozinha
a("coz_geladeira","cozinha","abertura","O",T,"geladeira")
a("coz_cadeira_meio","cozinha","movimento","M",T,"cadeira")
a("coz_mesa_posta","cozinha","aparicao","M",T,"mesa")
a("coz_fogao","cozinha","luz","M",T,["fogao","geladeira"])
a("coz_filtro","cozinha","sumico","M",T,"filtro")
a("coz_bule","cozinha","movimento","S",T,"mesa")
a("coz_agachado","cozinha","presenca","O",(2,3),"geladeira")
a("coz_rosto_janela","cozinha","presenca","S",(2,3),"janela")
a("coz_gavetas","cozinha","abertura","M",(2,3),"pia",vivo=True)
a("coz_faca","cozinha","aparicao","M",(2,3),"mesa")
a("coz_mastigar","cozinha","som","M",(2,3),"som_cozinha",ferr="mic")
a("coz_potes","cozinha","abertura","O",(2,),"geladeira",ev=(2,),evid="E7")
a("coz_cadeiras_voam","cozinha","movimento","O",T,["cadeira","cadeiras","meio"])
a("coz_armarios","cozinha","abertura","O",T,["pia","guarda"])
a("coz_sangue_pia","cozinha","sangue","M",(2,3),["pia","chao_pia"])
a("coz_fuligem","cozinha","marca","O",T,["parede","vassoura"])
a("coz_facas","cozinha","aparicao","M",(2,3),"porta")
a("coz_pratos_voam","cozinha","movimento","O",(2,3),["guarda","ar"])
a("coz_pinguim","cozinha","movimento","S",T,["mesa","pinguim"])
a("coz_folhinhas","cozinha","aparicao","M",T,["parede_gel"])
a("coz_ratos","cozinha","aparicao","M",T,["mesa","meio"])
a("coz_maos_mesa","cozinha","presenca","M",(2,3),["mesa","meio","cadeira"])
a("coz_mulher_fogao","cozinha","presenca","M",T,["fogao","geladeira"])
a("coz_cabeca","cozinha","aparicao","O",(2,3),["mesa"])
a("coz_garrafas","cozinha","movimento","M",T,["meio","engradado"])
a("coz_geladeira_anda","cozinha","movimento","O",(2,3),["geladeira","cadeira","meio","pinguim","porta"])
a("coz_luz","cozinha","luz","O",T,"lampada")
# Corredor
a("cor_vulto","corredor","presenca","S",T,["fundo","passadeira"],passos=3)
a("cor_porta_vo","corredor","abertura","O",T,"porta_vo")
a("cor_crucifixo","corredor","movimento","M",T,"crucifixo")
a("cor_maos","corredor","marca","M",T,"parede")
a("cor_quadro","corredor","sumico","S",T,"quadro")
a("cor_riscos","corredor","marca","S",(1,),"rodape",ev=(1,),evid="E3")
a("cor_lampada","corredor","movimento","M",(2,3),["lampada","teto"],vivo=True)
a("cor_passadeira","corredor","movimento","S",(2,3),"passadeira")
a("cor_passos","corredor","som","S",(2,3),"som_corredor",ferr="mic")
a("cor_teto","corredor","presenca","O",(3,),["teto","fundo"])
a("cor_frio","corredor","presenca","S",(2,3),"frio",ferr="term")
# Só a térmica mostra: o calor que alguém deixou, onde não há ninguém. Um por cômodo
for i,c in (('gua_calor_parede', 'guarita'), ('fre_calor_pneu', 'frente'), ('sala_calor_sofa', 'sala'), ('coz_calor_mesa', 'cozinha'), ('jar_calor_terra', 'jardim'), ('cor_calor_pes', 'corredor'), ('ban_calor_banheira', 'banheiro'), ('davi_calor_embaixo', 'davi'), ('vo_calor_cama', 'vo'), ('por_calor_tijolo', 'porao'), ('sot_calor_bau', 'sotao')): a(i,c,"marca","S",(2,3),"calor",ferr="term")
a("cor_sangue_porta","corredor","sangue","M",(2,3),["porta_vo","passadeira"])
a("cor_arrasto","corredor","sangue","O",(2,3),["passadeira","fundo"])
a("cor_cadeira_rodas","corredor","aparicao","O",T,["passadeira","fundo"],passos=3)
a("cor_mesa_voa","corredor","movimento","O",(2,3),["mesinha","passadeira","fundo"])
a("cor_telefone","corredor","movimento","M",T,["mesinha","passadeira"])
a("cor_quadros","corredor","imagem","S",T,["quadro","quadros"])
a("cor_espelho","corredor","presenca","M",(2,3),["espelho","passadeira"])
a("cor_parede_rosto","corredor","presenca","M",T,["parede","passadeira"])
a("cor_bola","corredor","aparicao","S",T,["passadeira","fundo"],passos=3)
a("cor_escrito","corredor","marca","O",(2,3),"parede")
a("cor_velas","corredor","aparicao","O",(2,3),["passadeira","fundo","porta_vo"])
a("cor_fila","corredor","presenca","O",(2,3),["passadeira","fundo","parede"])
a("cor_garras","corredor","marca","M",T,"parede")
a("cor_agua","corredor","aparicao","O",(2,3),["passadeira","fundo"])
a("cor_luz","corredor","luz","O",T,"lampada")
# Davi
a("davi_coelho","davi","movimento","S",(2,3),"coelho")
a("davi_caixinha","davi","aparelho","M",(2,3),"caixinha")
a("davi_mao","davi","presenca","S",(2,3),"debaixo",vivo=True)
a("davi_cavalinho","davi","movimento","M",(2,3),"cavalinho",vivo=True)
a("davi_guarda_roupa","davi","abertura","M",(2,3),"guarda_roupa")
a("davi_cama","davi","presenca","M",(2,3),["cama","coelho","cubos"])
a("davi_cubos","davi","aparicao","S",(2,3),"cubos")
a("davi_luz","davi","luz","M",(2,3),"lampada")
a("davi_desenho","davi","aparicao","M",(2,),"parede",ev=(2,),evid="E5")
a("davi_cama_voa","davi","movimento","O",(2,3),["cama","coelho","meio"],flutua=True)
a("davi_brinquedos","davi","movimento","M",(2,3),["cubos","coelho","trem","bola","meio"])
a("davi_lousa","davi","marca","S",(2,3),"lousa")
a("davi_garranchos","davi","marca","M",(3,),["parede"])
a("davi_janela","davi","presenca","M",(2,3),"janela")
a("davi_trem","davi","movimento","S",(2,3),"trem",vivo=True)
a("davi_guarda_porta","davi","movimento","O",(2,3),["guarda_roupa","caixinha","porta"])
a("davi_lencol","davi","presenca","O",(2,3),["meio","banquinho"])
a("davi_pipa","davi","movimento","M",(2,3),["pipa","cama"],flutua=True)
a("davi_cama_terra","davi","aparicao","M",(2,3),["cama","coelho"])
a("davi_coelho_fora","*","aparicao","M",(3,),["coelho","mesa","meio","passadeira"],comodos=["sala","cozinha","corredor","vo","porao"])
# Vó
a("vo_cadeira_balanca","vo","movimento","M",T,"cadeira",vivo=True,exige_cadeira=True)
a("vo_abajur","vo","luz","O",T,"abajur")
a("vo_cortina","vo","abertura","M",T,"cortina")
a("vo_flores","vo","aparicao","S",T,"flores")
a("vo_chinelos","vo","sumico","S",(1,2),"chinelos")
a("vo_chinelos_porta","vo","movimento","S",(2,3),"chinelos")
a("vo_tapete","vo","movimento","M",(1,2),"tapete")
a("vo_pano_luto","vo","imagem","M",T,"retrato",ev=(1,),evid="E1")
a("vo_ela_sentada","vo","presenca","O",(2,),["cadeira","ela"],depois="03:40")
a("vo_ela_em_pe","vo","presenca","O",(2,),["tapete","ela"],ev=(2,))
a("vo_ela_cama","vo","presenca","M",(2,),["cama","ela"])
a("vo_mancha_rosto","vo","marca","S",(2,3),["parede","retrato"])
a("vo_escrito","vo","marca","O",(2,3),["parede","retrato"])
a("vo_cadeira_volta","vo","movimento","M",(2,),"cadeira",ev=(2,),evid="E6")
a("vo_cadeira_camera","vo","movimento","O",(3,),"cadeira",ev=(3,))
a("vo_alcapao_aberto","vo","abertura","O",(3,),"tapete")
a("vo_1979","vo","interferencia","O",(3,),["tudo_vo","cadeira","tapete"],ev=(3,))
a("vo_calor","vo","presenca","S",(3,),"calor",ferr="term")
a("vo_cadeira_voa","vo","movimento","O",T,["cadeira","tapete"],flutua=True,exige_cadeira=True)
a("vo_sangue_retrato","vo","sangue","M",(2,3),["parede","retrato"])
a("vo_treze","vo","marca","M",T,["parede"])
a("vo_velas","vo","aparicao","M",T,["cadeira","tapete","chinelos"],exige_cadeira=True)
a("vo_maos","vo","presenca","S",T,["cama","tapete_pe"])
a("vo_bau","vo","movimento","M",T,["bau","porta"])
a("vo_lampada","vo","luz","O",T,["lampada_teto"],vivo=True)
a("vo_quadros","vo","imagem","S",T,"quadros")
a("vo_tres","vo","presenca","O",(2,3),["cadeira","tapete","chinelos","ela"],exige_cadeira=True)
a("vo_cabelo","vo","aparicao","M",(1,2),["tapete_pe","tapete"])
a("vo_cruz","vo","movimento","S",T,"cruz")
a("vo_colcha_de_pe","vo","presenca","O",T,["cama","tapete","ela"])
a("vo_pegadas_parede","vo","marca","S",T,["parede"])
# Porão
a("por_velas","porao","luz","M",(3,),"velas")
a("por_tigelas","porao","aparicao","M",(3,),["tigelas","velas"])
a("por_escada","porao","movimento","M",(3,),"escada")
a("por_unhas","porao","marca","S",(3,),"pedra")
a("por_respira","porao","som","S",(3,),"som_porao",ferr="mic")
a("por_quinta_foto","porao","aparicao","M",(3,),"fotos",ev=(3,),evid="E9")
a("por_inquilino","porao","presenca","O",(3,),"poco")
a("por_cadeira","porao","aparicao","M",(3,),["escada","frente_cam"])
a("por_sangue","porao","sangue","M",(3,),["chao","balde"])
a("por_balde","porao","movimento","M",(3,),["balde","chao"],flutua=True)
a("por_roda","porao","presenca","O",(3,),["poco","frente_cam","balde","ela"])
a("por_fotos_viradas","porao","imagem","S",(3,),"fotos")
a("por_mesa_virada","porao","movimento","O",(3,),["tigelas","velas","mesa"])
a("por_escrito","porao","marca","M",(3,),["parede"])
a("por_cavalinho","porao","aparicao","M",(3,),["balde","chao"])
a("por_potes","porao","movimento","M",(3,),["prateleira","chao","balde"])
a("por_vulto","porao","presenca","M",(3,),["ela","pa"])
a("por_fechado","porao","movimento","M",(3,),["poco"])
a("por_pegadas","porao","marca","S",(3,),["chao"])
a("por_luz","porao","luz","O",(3,),"lampada")
# Interferência em qualquer câmera
Q=["frente","sala","cozinha","corredor","davi","vo","porao","banheiro","jardim","sotao"]
a("int_repete","*","interferencia","S",(2,3),"camera",comodos=Q)
a("int_gira","*","interferencia","M",(2,3),"camera",comodos=["sala","cozinha","corredor","davi","vo","porao","banheiro","sotao"])
a("int_rosto_lente","*","interferencia","O",(2,3),"camera",comodos=Q)
a("int_dia","*","interferencia","M",(2,3),"camera",comodos=["frente","sala","cozinha","corredor","davi","vo","banheiro","jardim"])
a("int_data","*","interferencia","S",T,"letras",comodos=Q+["guarita"],forca=1); a("int_hora","*","interferencia","S",T,"letras",comodos=Q+["guarita"],forca=1)      # o letreiro de uma câmera só está errado
a("int_gemeo","*","interferencia","O",(2,3),"tudo_camera",comodos=["sala","cozinha","corredor","davi","vo","porao","banheiro","sotao"],forca=3)      # a câmera mostra outro cômodo, em modo fantasma
a("cam_fora","*","interferencia","O",T,"camera",ev=T,especial=True,comodos=Q)      # a câmera morre, e fica morta até alguém reportar
# Quem anda pela casa (só por evento)
a("ela_anda","*","presenca","O",(3,),"ela",ev=(3,),especial=True,comodos=Q)
a("lav_quarto","*","presenca","M",(3,),"lavador",ev=(3,),especial=True,comodos=Q)
a("sala_cracha_azul","sala","presenca","O",(2,),"meio",ev=(2,),especial=True)
a("sala_bandidos","sala","invasor","O",(2,3),["meio","porta","poltrona","cesto","mesa","retratos","frente_cam"],ev=(2,3))
a("sala_tv","sala","aparelho","M",T,"tv",vivo=True)
a("sala_tv_rosto","sala","aparelho","M",(2,3),"tv",vivo=True)
a("sala_poltrona_voa","sala","movimento","O",T,["poltrona1","meio"],flutua=True)
a("sala_sofa_virado","sala","movimento","O",T,["sofa"])
a("sala_sangue_quadro","sala","sangue","M",(2,3),["parede","retratos"])
a("sala_marca_chao","sala","marca","M",T,["frente_cam"])
a("sala_cortina_alguem","sala","presenca","M",T,["cortina","janela"])
a("sala_santo","sala","movimento","S",T,"oratorio")
a("sala_roca","sala","movimento","M",T,"roca",vivo=True)
a("sala_casaco","sala","movimento","M",T,["cabideiro","frente_cam"])
a("sala_malas","sala","aparicao","M",T,["porta","frente_cam"])
a("sala_tapete","sala","corpo","O",T,["tapete","frente_cam","mesa"])
a("sala_abajur","sala","luz","M",T,"abajur")
a("sala_fios","sala","aparicao","M",(2,3),["ar"])
a("sala_pegadas","sala","marca","S",T,["frente_cam","porta"])
a("sala_tres_lencois","sala","presenca","O",(2,3),["frente_cam","roca","meio"])
# Só o microfone pega
a("sala_choro","sala","som","M",(2,3),"som_sala",ferr="mic")
a("vo_reza","vo","som","M",(2,3),"som_vo",ferr="mic")
a("davi_canta","davi","som","M",(2,3),"som_davi",ferr="mic")
# Só a câmera fantasma mostra: quem viveu e morreu nesta casa, no lugar em que ficava. Vêm só pela agenda (grupo "fantasma")
FANT=lambda id,c,n,lug,**k: a(id,c,"fantasma","M",n,lug,ev=n,ferr="fant",**k)
FANT("vo_fant_olavo","vo",T,["fant_vo","bau"]); FANT("sala_fant_olavo","sala",T,["fant_sala","poltrona1"]); FANT("coz_fant_rosa","cozinha",T,["fant_coz","meio"]); FANT("frente_fant_rosa","frente",T,["fant_frente","caminho"]); FANT("frente_fant_cortejo","frente",T,["fant_frente","caminho"])
FANT("sala_fant_familia","sala",(2,3),["fant_sala","meio","sofa","tapete"]); FANT("cor_fant_doze","corredor",(2,3),["fant_cor","fundo","passadeira"],passos=3); FANT("davi_fant_vo","davi",(2,3),["fant_davi","cama"]); FANT("davi_fant_menina","davi",(2,3),["fant_davi","meio","guarda_roupa"]); FANT("por_fant_vigias","porao",(3,),["fant_por","poco"])
# ── paradas na tela, até alguém reportar ──
a("frente_comprida","frente","presenca","O",(2,3),["rua","muro"]); a("frente_encapuzados","frente","presenca","O",(2,3),["gramado","caminho"]); a("frente_maos_terra","frente","presenca","O",(2,3),"gramado")
a("frente_varal_sumiu","frente","sumico","S",(1,2),"varal"); a("frente_sombra","frente","sombra","M",T,"gramado")
a("sala_sem_rosto","sala","presenca","O",(2,3),["roca","frente_cam"]); a("sala_pendente","sala","presenca","O",(3,),["ar","sofa"]); a("sala_buraco","sala","buraco","O",(3,),["frente_cam","porta"]); a("sala_radio_sumiu","sala","sumico","S",(1,2),"radio")
a("coz_jantar","cozinha","presenca","O",(2,3),["mesa","cadeiras","cadeira"]); a("coz_grita","cozinha","presenca","O",T,"meio"); a("coz_cadeira_sumiu","cozinha","sumico","S",(1,2),"cadeira"); a("coz_sombra","cozinha","sombra","M",T,"mesa"); a("coz_geladeira_funda","cozinha","buraco","O",(3,),"geladeira")
a("cor_comprida","corredor","presenca","O",(2,3),["fundo","passadeira","teto"]); a("cor_meninas","corredor","presenca","M",(1,2),["passadeira","fundo"]); a("cor_ponte","corredor","presenca","O",(2,3),["passadeira","fundo"]); a("cor_buraco","corredor","buraco","O",(3,),["passadeira","fundo"])
a("cor_espelho_sumiu","corredor","sumico","M",(1,2),["espelho","passadeira"]); a("cor_botas","corredor","aparicao","S",(1,2),"passadeira"); a("cor_sombra","corredor","sombra","M",T,"parede")
a("davi_debaixo","davi","presenca","O",(2,3),["debaixo","meio"]); a("davi_olho","davi","presenca","O",(2,3),"janela"); a("davi_maos_cama","davi","presenca","O",(3,),["cama","coelho","debaixo"]); a("davi_cavalinho_sumiu","davi","sumico","S",(2,3),"cavalinho"); a("davi_sombra","davi","sombra","M",(2,3),"parede")
a("vo_pendente","vo","presenca","O",(2,3),["porta","cruz"]); a("vo_no_canto","vo","presenca","M",T,["canto_vo"]); a("vo_encapuzados","vo","presenca","O",(2,3),["cama","tapete","tapete_pe","ela"]); a("vo_bau_fundo","vo","buraco","O",(3,),"bau"); a("vo_sombra","vo","sombra","M",T,["parede"]); a("vo_costura","vo","aparelho","M",T,["costura","chinelos"])
a("por_no_canto","porao","presenca","M",(3,),["pa","ela"]); a("por_ponte","porao","presenca","O",(3,),["frente_cam","chao"]); a("por_grita","porao","presenca","O",(3,),["frente_cam","poco","ela"]); a("por_barril","porao","sumico","S",(3,),"barril")
# ela, em pé, num canto da casa: fica ali até alguém reportar (na última noite ela anda sozinha, e isto não vem)
for c,l in (("sala",["ela","canto"]),("cozinha",["ela","meio"]),("corredor",["ela","fundo"]),("vo",["ela","tapete"])): a("ela_relance_"+c,c,"presenca","M",(1,),l)
# ── roubo: quem entra vem só pela agenda (acao "bandidos"), de cômodo em cômodo; o corpo é o que a casa deixa ──
R=lambda id,c,n,lug: a(id,c,"invasor","O",n,lug,ev=n); M_=lambda id,c,n,lug: a(id,c,"corpo","O",n,lug,ev=n)
R("sala_ladrao_tv","sala",T,["tv","porta","frente_cam"]); R("coz_ladrao","cozinha",T,["pia","meio"]); R("cor_ladrao","corredor",T,["mesinha","passadeira"]); R("vo_ladrao","vo",T,["bau","chinelos","tapete","porta"])
M_("sala_ladrao_sofa","sala",T,"sofa"); M_("coz_ladrao_facas","cozinha",(2,3),["meio","cadeira"]); M_("cor_ladrao_teto","corredor",(2,3),["teto","passadeira"]); M_("vo_ladrao_bau","vo",(2,3),"bau"); M_("davi_ladrao_armario","davi",(2,3),"guarda_roupa"); M_("por_ladrao_poco","porao",(3,),["poco","frente_cam"]); M_("frente_ladrao_morto","frente",(2,3),"gramado")
# ── a história da casa: um instante do passado, parado na frente da câmera (historia.txt; as cenas estão em tools/blender/lore_*.py). Vem só pela agenda ──
HIST={}
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"historia.txt"),encoding="utf-8"):
    if "|" not in l or l[0]=="#": continue
    i,c,t,f,n,lug=[x.strip() for x in l.split("|")]; n=[int(x) for x in n.split()]; a(i,c,t,"O",n,lug.split(),ev=n); HIST[i]=(int(f),n)
# ── as da rodada 7: uma ficha por aparição em tools/dados/novas/<cômodo>.txt ──
AGENDA=[]
for b in novas.le():
    k={x:b[x] for x in ("passos","comodos") if x in b}
    a(b["id"],b["comodo"],b["tipo"],b["grav"],b["noites"],b["lugar"],vivo=bool(b.get("vivo",0)),ev=b["noites"] if b.get("agenda") else (),ferr=b.get("ferramenta"),depois=b.get("depois"),forca=b["forca"],encara=b.get("olhar",0),**({"flutua":True} if b.get("visual",{}).get("tipo")=="flutua" else {}),**({"historia":True} if b.get("historia") else {}),**k)
    if b.get("agenda"): AGENDA.append(b)
# ── portas que duas câmeras mostram ──
# {porta: {cômodo: [o lugar dela ali, a imagem dela mudada]}}. Ficam fechadas, e mudada é aberta; a do Davi, desde a Noite 2, fica entreaberta para o Corredor, e mudada é
# fechada (a imagem do Corredor é "": quem a fecha de lá já traz a porta na própria imagem).
PORTAS={"frente":{"frente":["porta_frente","frente_porta"],"sala":["porta","sala_porta_frente"]},"vo":{"corredor":["porta_vo","cor_porta_vo"],"vo":["porta","vo_porta"]},"davi":{"corredor":["porta_davi",""],"davi":["porta","davi_porta_fecha"]}}
# Quanto cada uma aparece de verdade na tela, medido por visibilidade_test: estas mudam a imagem um pouco menos do que o tipo delas pediria.
MENOS={"frente_fant_rosa":"S","frente_pegadas":"S","sala_fant_olavo":"S","sala_ladrao_sofa":"M","coz_faca":"S","coz_sombra":"S","vo_pratos":"M"}
for d in A: d["grav"]=MENOS.get(d["id"],d["grav"])
# Quem mexe em cada uma. A porta é uma só: a câmera do outro lado mostra a mesma mudança ("viz"), e reportar de lá resolve esta aqui. Cena nova que abra ou feche uma delas entra nesta linha.
MEXE={"sala_porta_frente":"frente","sala_bandidos":"frente","sala_ladrao_tv":"frente","vo_ladrao":"vo","cor_porta_vo":"vo","cor_fila":"davi"}
LADO={i:{"id":i,"lugar":[l]} for p in PORTAS.values() for l,i in p.values() if i and i not in {d["id"] for d in A}}      # imagens que só existem para o outro lado: também disputam lugar na câmera
assert not set(MEXE)-{d["id"] for d in A}, set(MEXE)-{d["id"] for d in A}
fora=[d["id"] for d in A if d["tipo"]=="abertura" and d["id"] not in MEXE and any(PORTAS[p].get(d["comodo"],[""])[0] in d["lugar"] for p in PORTAS)]; assert not fora,("abre uma porta que outra câmera mostra e não está em MEXE:",fora)
# Força: 1 leve (tem explicação: vento, bicho, ladrão, casa velha) | 2 estranha (alguém esteve ali) | 3 medonha. A hora diz qual pode vir (nights.json, "forca").
F1="""frente_portao frente_poste frente_bandidos frente_anao frente_farol frente_varal_sumiu sala_poltrona_camera sala_relogio sala_porta_frente sala_radio sala_cadeira_a_mais sala_luz_respira sala_croche sala_livro_visitas sala_bandidos sala_tv sala_santo sala_casaco sala_malas sala_abajur
 sala_ladrao_tv sala_radio_sumiu coz_geladeira coz_cadeira_meio coz_mesa_posta coz_fogao coz_filtro coz_bule coz_armarios coz_pinguim coz_garrafas coz_luz coz_ladrao coz_cadeira_sumiu cor_porta_vo cor_quadro cor_passadeira cor_telefone cor_luz cor_ladrao cor_espelho_sumiu cor_botas
 davi_coelho davi_guarda_roupa davi_luz davi_brinquedos davi_cavalinho_sumiu vo_abajur vo_cortina vo_chinelos vo_chinelos_porta vo_tapete vo_pano_luto vo_quadros vo_ladrao por_potes por_luz por_barril int_repete""".split()
F3="""frente_sangue frente_cruzes frente_cova frente_velas frente_banco_alguem frente_escrito frente_arvore frente_varal frente_banco_voa frente_comprida frente_encapuzados frente_maos_terra frente_ladrao_morto
 sala_mulher_sofa sala_velorio sala_tv_rosto sala_poltrona_voa sala_sofa_virado sala_sangue_quadro sala_cortina_alguem sala_tapete sala_tres_lencois sala_cracha_azul sala_sem_rosto sala_pendente sala_buraco sala_ladrao_sofa ela_relance_sala
 coz_agachado coz_rosto_janela coz_cadeiras_voam coz_sangue_pia coz_facas coz_pratos_voam coz_folhinhas coz_maos_mesa coz_mulher_fogao coz_cabeca coz_jantar coz_grita coz_ladrao_facas coz_geladeira_funda ela_relance_cozinha
 cor_vulto cor_teto cor_sangue_porta cor_arrasto cor_cadeira_rodas cor_mesa_voa cor_espelho cor_parede_rosto cor_escrito cor_velas cor_fila cor_comprida cor_meninas cor_ponte cor_buraco cor_ladrao_teto ela_relance_corredor
 davi_mao davi_cama davi_cama_voa davi_janela davi_lencol davi_debaixo davi_olho davi_maos_cama davi_ladrao_armario
 vo_ela_sentada vo_ela_em_pe vo_ela_cama vo_escrito vo_cadeira_camera vo_alcapao_aberto vo_1979 vo_cadeira_voa vo_sangue_retrato vo_velas vo_maos vo_tres vo_cabelo vo_colcha_de_pe vo_pendente vo_no_canto vo_encapuzados vo_ladrao_bau vo_bau_fundo ela_relance_vo
 por_inquilino por_sangue por_balde por_roda por_vulto por_ladrao_poco por_no_canto por_ponte por_grita int_rosto_lente ela_anda lav_quarto""".split()
# Imagens que não cabem juntas (medidas por tools/cruza.py na própria arte): cada grupo que briga entre si ganha um lugar em comum, "#sala3", e só sai um por vez.
def separa(pares):
    por={**{d["id"]:d for d in A},**LADO}; q=0
    for c,L in pares.items():
        L=[tuple(sorted(x)) for x in L if x[0] in por and x[1] in por]; viz={}
        for p,r in L: viz.setdefault(p,set()).add(r); viz.setdefault(r,set()).add(p)
        falta={x for x in L if not set(por[x[0]]["lugar"])&set(por[x[1]]["lugar"])}; k=0
        while falta:
            g=list(min(falta)); k+=1
            for s in sorted(viz,key=lambda s:(-len(viz[s]),s)):
                if s not in g and all(s in viz[x] for x in g): g.append(s)
            for s in g: por[s]["lugar"]=[*por[s]["lugar"],"#%s%d"%(c,k)]
            falta={x for x in falta if not(x[0] in g and x[1] in g)}; q+=1
    return q
CRUZA=os.path.join(os.path.dirname(os.path.abspath(__file__)),"cruza.json"); CRUZA=json.load(open(CRUZA,encoding="utf-8")) if os.path.isfile(CRUZA) else {}
print(sum(map(len,CRUZA.values())),"pares não cabem juntos;",separa(CRUZA),"grupos")
por={**{d["id"]:d for d in A},**LADO}
for i,p in MEXE.items(): por[i]["porta"]=p; por[i]["viz"]=[[c,por[img]["lugar"],img] for c,(l,img) in PORTAS[p].items() if c!=por[i]["comodo"]]      # [cômodo do outro lado, os lugares dela ali, a imagem]
R=json.load(open(D+"rooms.json",encoding="utf-8"))                 # e o que não cabe com ela, quando ela anda pela casa
for c,L in CRUZA.items():
    if c in R["comodos"]: R["comodos"][c]["ela_nao"]=sorted(x[1-x.index("ela_"+c)] for x in L if "ela_"+c in x)
R["portas"]=PORTAS
grava("rooms.json",R)
nao=(set(F1)|set(F3))-{d["id"] for d in A}; assert not nao and not set(F1)&set(F3), (nao,set(F1)&set(F3))
# Quem percebe que está sendo olhado (core/encara.gd): gente, corpo, vulto e fantasma, sempre; das outras, as que têm olho ou alguém dentro. Ladrão é gente viva: vê a câmera e a quebra.
OLHO="""frente_gatos frente_janela_acesa sala_tv_rosto sala_velorio sala_buraco sala_caixote coz_cabeca coz_geladeira_funda cor_buraco vo_1979 vo_cabelo vo_mancha_rosto vo_bau_fundo por_caixao int_rosto_lente""".split()
assert not set(OLHO)-{d["id"] for d in A}, set(OLHO)-{d["id"] for d in A}
for d in A:
    if "forca" not in d: d["forca"]=HIST[d["id"]][0] if d["id"] in HIST else 1 if d["id"] in F1 else 3 if d["id"] in F3 else 2
    if "encara" not in d and (d["tipo"] in ("presenca","fantasma","corpo","sombra","invasor") or d["id"] in OLHO): d["encara"]=2 if d["tipo"]=="invasor" else 1
    if not d.get("encara"): d.pop("encara",None)
grava("anomalies.json",A,True)
print(len(A),"anomalias"); ids=[x["id"] for x in A]; assert len(set(ids))==len(ids)

# Tudo o que pode acontecer. Nada tem hora fixa: "quando" é a janela em que o sorteio (core/agenda.gd) escolhe a hora. "sempre": o que a noite não dispensa, e só a
# hora muda. Todos os outros disputam vaga no grupo deles, pelo peso; o que já veio nas últimas partidas pesa bem menos. grande=True: ninguém vem em cima dele
# (ocupa = segundos). apos/folga: só depois de outro. noite={"3":[...]}: janela diferente naquela noite.
E=[]
def e(id,noites,acao,quando,grupo="",**k): E.append({"id":id,"noites":list(noites),"acao":acao,"quando":list(quando),"grupo":grupo,**k})
# ── as evidências: duas ou três por noite, e as que você ainda não tem vêm antes ──
for i,n,q,x in (("E2",1,("00:50","02:50"),"sala_livro_visitas"),("E3",1,("03:36","05:20"),"cor_riscos"),("E1",1,("01:00","05:20"),"vo_pano_luto"),("E5",2,("00:35","05:00"),"davi_desenho"),("E7",2,("00:35","05:10"),"coz_potes"),("E6",2,("00:50","05:10"),"vo_cadeira_volta"),("E9",3,("00:25","05:00"),"por_quinta_foto")):
    e(i,(n,),"anomalia",q,"evidencia",anomalia=x,evidencia=i)
e("DOZE",(2,),"voz_radio",("00:50","05:05"),"evidencia",voz="DOZE",dura=20,evidencia="E8",grande=True,ocupa=22); e("E11",(3,),"saem_cinco",("01:50","04:40"),"evidencia",evidencia="E11",dura_ate=40)
# ── o que a noite não dispensa ──
e("caixa",(1,),"libera",("03:52","04:25"),ferramenta="caixa",fala="ADEMAR_CAIXA",sempre=True); e("fant",(1,),"libera",("03:08","03:26"),ferramenta="fant",fala="ADEMAR_FANT",sempre=True)
e("ela_sai",(3,),"ela_sai",("00:40","03:10"),anomalia="vo_cadeira_camera",sempre=True)
e("acorda",(3,),"casa_acorda",("04:55","05:30"),ate="05:58",sempre=True); e("olha",(3,),"fala",("05:50","05:50"),fala="ADEMAR_OLHA",sempre=True); e("escolha",(3,),"escolha",("05:59","05:59"),sempre=True)
e("folha",(3,),"folha",("04:41","04:50"),fala="ADEMAR_FOLHA",sempre=True)                     # a virada: o quarto Lavador nunca esteve vivo
e("term",(2,),"libera",("00:48","01:02"),ferramenta="term",fala="ADEMAR_TERM",sempre=True)
e("telinha",(2,),"fala",("00:22","00:34"),fala="ADEMAR_TELINHA",sempre=True)                    # a prova do que é da sua cabeça: a telinha não mostra
# ── uma câmera sai do ar, e só volta se alguém reportar ──
e("camera_1",(1,2,3),"camera_fora",("00:55","05:25"),"camera"); e("camera_2",(2,3),"camera_fora",("00:40","05:35"),"camera")
# ── 03:33: sempre alguma coisa, nunca se sabe qual ──
H=("03:33","03:33")
e("333_cadeira",(2,3),"anomalia",H,"hora333",anomalia="vo_cadeira_balanca",peso=2); e("333_trava",(1,2,3),"trava_relogio",H,"hora333",dura=15,peso=2,grande=True,ocupa=16); e("333_todas",(1,2,3),"hora_morta",H,"hora333",escuro=6,anomalias=2,grande=True,ocupa=12)
e("333_vazia",(1,2,3),"cadeira_vazia",H,"hora333",dura=6); e("333_tel",(1,2,3),"telefone_tres",H,"hora333",regra5=True); e("333_1979",(3,),"anomalia",H,"hora333",anomalia="vo_1979",peso=2); e("333_pe",(2,),"anomalia",H,"hora333",anomalia="vo_ela_em_pe",peso=2)
# ── acontecimentos grandes ──
e("morta",(1,2,3),"hora_morta",("00:50","05:20"),"grande",noite={"1":["03:45","05:15"]},escuro=6,anomalias={"sorteia":[1,2]},fala="ADEMAR_NORMAL",grande=True,ocupa=16,peso=1.5)
e("queda",(1,2,3),"queda",("01:00","05:10"),"grande",grande=True,ocupa=45,noite={"1":["03:45","05:05"]},peso=1.2)
e("outro",(1,2,3),"outro_na_cadeira",("00:45","05:20"),"grande",noite={"1":["03:45","05:15"]},dura={"sorteia":[10,12,15]},grande=True,ocupa=30,contra=["333_vazia"])
e("vazia",(1,2,3),"cadeira_vazia",("00:45","05:25"),"grande",noite={"1":["03:45","05:20"]},dura=6,peso=0.7,contra=["333_vazia"])
e("tres",(3,),"saem_tres",("00:50","04:40"),"grande",dura_ate=80)
e("cochilo",(2,3),"hora_morta",("00:50","05:15"),"grande",escuro=9,anomalias=2,peso=0.6,grande=True,ocupa=16)
# ── cenas da casa que só vêm por aqui ──
e("cena_pe",(2,),"anomalia",("02:30","05:15"),"cena",anomalia="vo_ela_em_pe"); e("cena_1979",(3,),"anomalia",("00:36","05:20"),"cena",anomalia="vo_1979",contra=["333_1979"])
e("cena_velorio",(3,),"anomalia",("00:36","05:20"),"cena",anomalia="sala_velorio"); e("cena_sentada",(2,),"anomalia",("01:30","05:15"),"cena",anomalia="vo_ela_sentada"); e("cena_mulher",(1,2,3),"anomalia",("00:36","05:20"),"cena",anomalia="sala_mulher_sofa",noite={"1":["03:36","05:20"]})
e("cena_teto",(3,),"anomalia",("00:36","05:20"),"cena",anomalia="cor_teto"); e("cena_agachado",(2,3),"anomalia",("00:36","05:20"),"cena",anomalia="coz_agachado"); e("cena_vulto",(1,2,3),"anomalia",("00:36","05:20"),"cena",anomalia="cor_vulto",noite={"1":["03:36","05:20"]}); e("cena_cadeira",(1,2,3),"anomalia",("00:36","05:20"),"cena",anomalia="vo_cadeira_balanca",noite={"1":["03:12","05:20"]},apos="fant",folga=25)
# ── quem morreu aqui: só a câmera fantasma mostra ──
for i,n in (("vo_fant_olavo",T),("sala_fant_olavo",T),("coz_fant_rosa",T),("frente_fant_rosa",T),("frente_fant_cortejo",T),("sala_fant_familia",(2,3)),("cor_fant_doze",(2,3)),("davi_fant_vo",(2,3)),("davi_fant_menina",(2,3)),("por_fant_vigias",(3,))):
    e("f_"+i,n,"anomalia",("00:36","05:25"),"fantasma",anomalia=i,**({"noite":{"1":["03:36","05:25"]}} if 1 in n else {}),apos="fant",folga=40,peso={"por_fant_vigias":3,"cor_fant_doze":2}.get(i,1))
# ── a história da casa: uma cena na primeira noite (depois das 3h), três na segunda e quatro na última; as que você ainda não viu vêm antes ──
for i,(f,n) in HIST.items(): e("hist_"+i,n,"anomalia",("00:36","05:20"),"historia",anomalia=i,**({"noite":{"1":["03:06","05:15"]}} if 1 in n else {}))
for b in AGENDA:
    so=b["tipo"]=="fantasma"                                                                  # o que só a câmera fantasma mostra espera ela chegar
    e("novo_"+b["id"],b["noites"],"anomalia",("00:36","05:25" if so else "05:20"),"fantasma" if so else "cena",anomalia=b["id"],**({"noite":{"1":["03:36","05:25"] if so else ["03:06","05:15"]}} if 1 in b["noites"] else {}),**(dict(apos="fant",folga=40) if so else {}))
# ── roubo: etapas = [cena de cada cômodo, por quantos segundos]; ninguém chamou a polícia, a casa pega, e o corpo fica onde ela quis ──
# Os homens andam (core/ladroes.gd). fora: de cada passagem, os pontos do lado de lá da porta, que a câmera não vê. cenas: entra (de onde vêm, um de cada lado), sai, fechadura (onde o primeiro
# se ajoelha para abrir a porta), fixa (a primeira parada: é ali que a bagunça aparece), tv (de onde ele a arranca). Tudo em [x, y, para que lado olha], na medida do cômodo.
grava("roubo.json",{"fora":{"frente":{"*":[[6.2,1.0]],"gramado":[[6.0,4.6]],"casa":[[-0.6,-0.75]]},"sala":{"frente":[[-0.75,1.10]],"*":[[5.9,3.2]]},"corredor":{"*":[[0.78,-1.3]],"vo":[[-0.5,5.0]],"davi":[[1.9,3.2]]},"vo":{"*":[[5.3,1.30]]}},
 "cenas":{"frente_bandidos":{"entra":["*","gramado"],"sai":"casa","volta":"*","fechadura":[-0.6,0.50,0]},"sala_bandidos":{"fixa":[3.75,1.85,-147]},"sala_ladrao_tv":{"tv":[0.80,3.36,-138],"sai":"frente"},
  "coz_ladrao":{"fixa":[3.62,2.62,172]},"cor_ladrao":{"fixa":[0.88,3.42,-92]},"vo_ladrao":{"fixa":[1.78,2.86,-90]}}})
# Na Noite 1, quando ele vem, é a virada: entra depois das duas, e às três em ponto a casa mostra o que é.
e("roubo_1",(1,),"bandidos",("02:08","02:26"),"roubo",quantos=1,etapas=[["frente_bandidos",48],["sala_ladrao_tv",40]],corpo="sala_ladrao_sofa",pega="03:00",demora=7,grande=True,ocupa=150)
B=lambda id,n,q,et,corpo,**k: e(id,n,"bandidos",("00:40","04:40"),"roubo",quantos=q,etapas=[[a,s] for a,s in et],corpo=corpo,grande=True,ocupa=sum(s for _,s in et)+30,**k)
B("roubo_teto",(2,3),2,[("frente_bandidos",40),("sala_bandidos",55)],"cor_ladrao_teto",arrasta=True,peso=1.5); B("roubo_facas",(2,3),1,[("frente_bandidos",38),("sala_bandidos",26),("coz_ladrao",50)],"coz_ladrao_facas"); B("roubo_bau",(2,3),1,[("frente_bandidos",36),("sala_bandidos",25),("cor_ladrao",36),("vo_ladrao",48)],"vo_ladrao_bau")
B("roubo_armario",(2,3),1,[("frente_bandidos",38),("sala_bandidos",26),("cor_ladrao",50)],"davi_ladrao_armario"); B("roubo_velas",(2,3),1,[("frente_bandidos",40),("sala_ladrao_tv",58)],"frente_ladrao_morto"); B("roubo_poco",(3,),2,[("frente_bandidos",36),("sala_bandidos",38),("cor_ladrao",30),("vo_ladrao",48)],"por_ladrao_poco",peso=1.5)
# ── rádio, telefone, secretária ──
e("reza",(1,2,3),"voz_radio",("00:25","05:30"),"voz",voz="REZA",dura=12,noite={"1":["03:20","05:30"]}); e("reza_2",(2,3),"voz_radio",("00:25","05:30"),"voz",voz="REZA_2",dura=14); e("nomes",(2,3),"voz_radio",("00:50","05:30"),"voz",voz="NOMES",dura=16)
e("doze_2",(3,),"voz_radio",("00:25","05:30"),"voz",voz="DOZE_2",dura=12); e("treze",(1,2,3),"voz_radio",("01:30","05:35"),"voz",voz="TREZE",dura=20,noite={"1":["03:36","05:35"]})
e("tel",(1,2,3),"telefone_tres",("00:25","05:15"),"telefone",noite={"1":["03:45","05:15"]},regra5={"sorteia":[True,True,False]},contra=["333_tel"])
e("celia_1",(1,),"recado",("03:50","05:20"),"recado",fala="CELIA_1"); e("celia_2",(2,3),"recado",("00:25","05:20"),"recado",fala="CELIA_2")
# ── quem vem à porta da guarita ──
e("nelson_1",(1,),"visita",("03:40","05:05"),"visita",visita="nelson_1",grande=True,ocupa=30,peso=1.5); e("nelson_2",(3,),"visita",("00:50","05:00"),"visita",visita="nelson_2",grande=True,ocupa=30,peso=2)
e("cracha",(2,3),"visita",("00:25","05:15"),"visita",visita="cracha_azul",grande=True,ocupa=30,peso=1.5); e("davi_voz",(2,3),"visita",("00:25","05:15"),"visita",visita="davi_voz",grande=True,ocupa=30,peso=1.5)
e("padeiro",(1,2),"visita",("03:50","05:15"),"visita",visita="padeiro",grande=True,ocupa=30,peso=1.3); e("moca",(1,2,3),"visita",("00:25","05:00"),"visita",visita="moca",grande=True,ocupa=30,peso=1.3,noite={"1":["03:40","05:10"]})
e("celia_porta",(2,3),"visita",("00:25","05:15"),"visita",visita="celia_porta",grande=True,ocupa=30,peso=1.3); e("onze",(3,),"visita",("00:25","05:15"),"visita",visita="onze",grande=True,ocupa=30,peso=2.5)      # é quem conta a saída
for i,n,q,p in r8.CHEGADAS: e("vis_"+i,n,"visita",q,"visita",visita=i,grande=True,ocupa=30,peso=p,**({"noite":{"1":["03:40","05:10"]}} if 1 in n else {}))
# ── o Ademar conta a história aos poucos: duas ou três conversas por noite, e as que você ainda não ouviu vêm antes ──
for n,l in {1:"AGENTES VEU NOME CADEIRA BENZIA QUATRO",2:"47 ROSA DOZE PORAO MENINO MENINOS",3:"POCO OLAVO VIGIAS FUNDOS OLHOS DESCULPA"}.items():
    for k in l.split(): e("h_"+k.lower(),(n,),"fala",("03:12","05:40") if k in ("VEU","NOME","CADEIRA") else ("00:25","02:55") if n==1 else ("00:15","05:40"),"conversa",fala="HIST_"+k)
# ── em volta da guarita: só som, sem nada para reportar. "natural": noite de rua, tem explicação (na Noite 1, até as 3h só vem disto) ──
for k,(som,leg,fo) in {"mato":("passos_mato","S_MATO",0.55),"criancas":("passos_criancas","S_CORRE",0.5),"unhas":("mic_unhas","S_UNHAS",0.35),"assobio":("assobio","S_ASSOBIO",0.4),"molhado":("passo_molhado","S_MOLHADO",0.6),"arrasta":("arrasta","S_ARRASTA_FORA",0.4),"resp":("respiracao_perto","S_RESP_PERTO",0.5),"madeira":("madeira_range","S_MADEIRA",0.7),"chora":("crianca","S_CRIANCA",0.35),"sino":("sino","S_SINO",0.35),"porta":("porta_casa","S_PORTA_CASA",0.5),"correm":("correm","S_CORREM",0.4),"portao":("portao","S_PORTAO",0.3),"caes":("cachorro","S_CAO",0.25),"rua":("passos_rua","S_RUA",0.45),"onibus":("onibus","S_ONIBUS",0.3)}.items():
    cedo=k in ("mato","madeira","sino","correm","portao","caes","rua","onibus")
    e("som_"+k,(1,2,3),"som",("00:12","05:45"),"natural" if cedo else "som",som=som,legenda=leg,forca=fo,noite={"1":["00:12","02:55"] if cedo else ["03:02","05:45"]})
# ── o equipamento se mexendo sozinho ──
e("troca",(1,2,3),"troca_sozinha",("00:40","05:30"),"truque",noite={"1":["03:36","05:30"]}); e("chuvisco",(1,2,3),"chuvisco",("00:40","05:30"),"truque",dura=2.6,peso=0.7,noite={"1":["00:40","02:55"]}); e("chuvisco_2",(2,3),"chuvisco",("00:40","05:30"),"truque",dura=3.2)
e("lampada",(1,2,3),"lampada",("00:20","05:40"),"truque",dura=5,noite={"1":["00:20","02:55"]}); e("radio_desliga",(1,2,3),"radio_sozinho",("00:40","05:40"),"truque",noite={"1":["00:40","02:55"]})
# Noite 1, antes das 3h: só o que tem explicação. Janela nova que fure a virada para aqui.
ANTES="E1 E2 roubo_1 camera_1 h_agentes h_benzia h_quatro som_mato som_madeira som_sino som_correm som_portao som_caes som_rua som_onibus lampada radio_desliga chuvisco".split()
furo=[x["id"] for x in E if 1 in x["noites"] and x.get("noite",{}).get("1",x["quando"])[0]<"03:00" and x["id"] not in ANTES]; assert not furo,("antes das 3h da Noite 1:",furo)
grava("events.json",E,True); print(len(E),"acontecimentos"); ids=[x["id"] for x in E]; assert len(set(ids))==len(ids)

# ── quem é da casa, na câmera fantasma: cada um na sua rotina, sem olhar para você. Não se reporta (core/moradores.gd) ──
# (figura de data/fantasmas.json, quadro(s) em que não olha, pessoa, noites, o que precisa estar livre). quadros em lista: a pessoa se mexe, um quadro atrás do outro, em "periodo" segundos.
M=lambda fig,q,pessoa,n,lug,**k:{"fig":fig,"q":q if isinstance(q,list) else [q],"pessoa":pessoa,"noites":list(n) if isinstance(n,(list,tuple)) else [n],"lugar":lug.split(),**k}
MORADORES={
 "vo":[M("vo_balanca",4,"avo",(1,3),"cadeira",sempre=True,livre=True),M("vo_costas",4,"avo",2,"cadeira",sempre=True,livre=True),M("vo_olavo",0,"olavo",T,"fant_vo bau cama",livre=True)],
 "sala":[M("sala_poltrona",0,"olavo",T,"poltrona1 fant_sala",livre=True),M("sala_poltrona",2,"olavo",T,"poltrona1 fant_sala tv",livre=True),M("sala_roca",0,"rosa",T,"roca fant_sala"),
         M("sala_familia",0,"rosa",(2,3),"meio sofa tapete fant_sala",gente=["rosa","olavo","menina","luto"],peso=0.6)],
 "cozinha":[M("coz_rosa",0,"rosa",T,"fant_coz meio",peso=1.4),M("coz_olavo",[0,1],"olavo",T,"mesa cadeira fant_coz",livre=True,periodo=7)],
 "corredor":[M("cor_doze",0,"doze",(2,3),"fant_cor fundo passadeira")],
 "davi":[M("davi_menina",0,"menina",T,"fant_davi meio guarda_roupa"),M("davi_cavalo",3,"menina",T,"cavalinho",livre=True)],
 "frente":[M("frente_rosa",0,"rosa",T,"fant_frente caminho"),M("frente_pneu",3,"menina",T,"balanco",livre=True),M("frente_cortejo",0,"luto",(2,3),"fant_frente caminho",peso=0.5),M("frente_varre",[0,1,2,3,4,3,2,1],"luto",T,"fant_frente caminho",periodo=5)],
 "jardim":[M("jar_cava",[0,1,2,3,3,0],"joaquim",T,"fant_jar gramado",periodo=9)],
 "banheiro":[M("ban_rosa",0,"rosa",T,"fant_ban pia")],
 "sotao":[M("sot_menina",0,"menina",T,"fant_sot meio"),M("sot_rosa",0,"rosa",T,"fant_sot meio")],
 "porao":[M("por_joaquim",[0,1,2,3,3,0],"joaquim",3,"fant_por meio",periodo=9)],
 "guarita":[M("gua_doze",0,"doze",T,"janela",sempre=True,desde={"1":"02:30","2":"01:45","3":"01:00"})],
}
grava("moradores.json",MORADORES)

# cam0: o que a CAM 0 mostra na porta da guarita enquanto a pessoa espera (tools/blender/comodo_guarita.py). Sem isso, não há ninguém ali. Quem não é gente tem sempre alguma
# coisa errada na imagem, ou não aparece.
grava("visitors.json",r8.VISITAS); grava("upgrades.json",r8.MELHORIAS); grava("night_rules.json",r8.REGRAS,True); print(len(r8.VISITAS)-1,"visitas,",len(r8.REGRAS),"regras de uma noite só")

grava("rules.json",[
 {"n":1,"noites":{"1":"v","2":"v","3":"v"}},{"n":2,"noites":{"1":"v","2":"v","3":"mentira"},"riscada":3},{"n":3,"noites":{"1":"v","2":"mentira","3":"v"},"extra":2},{"n":4,"noites":{"1":"v","2":"v","3":"v"}},
 {"n":5,"noites":{"1":"v","2":"v","3":"v"}},{"n":6,"noites":{"1":"v","2":"v","3":"v"}},{"n":7,"noites":{"1":"v","2":"v","3":"v"}},{"n":8,"noites":{"3":"mentira"}}],True)

# "ponto": onde está o objeto (metros, planta do cômodo). É nele que a mira confere: o recorte inteiro inclui a luz espalhada e o centro dele cai em outro lugar.
grava("evidence.json",[
 {"id":"E1","noite":1,"sempre":True,"comodo":"vo","anomalia":"vo_pano_luto","ponto":[4.57,3.75,2.12],"de":"05:00"},{"id":"E2","noite":1,"comodo":"sala","anomalia":"sala_livro_visitas","ponto":[1.95,2.33,0.46],"de":"01:20"},{"id":"E3","noite":1,"comodo":"corredor","anomalia":"cor_riscos","ponto":[1.49,5.05,1.10],"de":"03:00"},
 {"id":"E4","noite":1,"sempre":True,"comodo":"guarita","fixa":True,"ponto":[-6.218,8.33,0.96],"de":"00:00"},{"id":"E5","noite":2,"comodo":"davi","anomalia":"davi_desenho","ponto":[1.61,3.38,2.17],"de":"00:40"},{"id":"E6","noite":2,"comodo":"vo","anomalia":"vo_cadeira_volta","ponto":[2.23,3.80,0.74],"de":"03:33"},
 {"id":"E7","noite":2,"comodo":"cozinha","anomalia":"coz_potes","ponto":[0.62,2.62,0.95],"de":"01:00"},{"id":"E8","noite":2,"comodo":"radio","radio":True,"de":"03:12"},{"id":"E9","noite":3,"comodo":"porao","anomalia":"por_quinta_foto","ponto":[3.05,3.58,1.34],"de":"00:30"},
 {"id":"E10","noite":3,"comodo":"porao","fixa":True,"ponto":[2.35,1.72,0.5],"de":"00:00"},{"id":"E11","noite":3,"comodo":"frente","quinto":True,"ponto":[-2.82,9.465,0.86],"de":"04:30","ate":"05:55"},{"id":"E12","noite":0,"comodo":"foto","foto":True,"de":"00:00"}],True)

# por onde os Lavadores passam em cada câmera (metros, planta do cômodo) e onde o quarto deles fica parado
# portas: [a imagem da porta, de que ponto a que ponto do caminho (0–1) eles a seguram]. A do outro lado abre junto (Portas.da_equipe). Sem rota, a câmera não os mostra passando.
caminhos={
 "frente":{"rota":{"sala":[[-2.95,9.30,0.06],[-2.10,8.45,0.12],[-0.60,7.65,0.12],[-0.60,6.75,0.07],[-0.60,2.80,0.07],[-0.60,2.46,0.14],[-0.60,2.12,0.28],[-0.60,1.80,0.42],[-0.60,-0.55,0.42]]},"portas":{"*":[["frente_portao",0.20,0.44],["frente_porta",0.80,1.0]]},"canto":[0.55,5.15,0.05]},
 "sala":{"rota":{"*":[[-0.7,1.1],[0.7,1.08],[1.75,0.82],[3.05,0.98],[3.95,1.75],[4.45,2.75],[5.9,3.2]]},"portas":{"*":[["sala_porta_frente",0.0,0.30]]},"canto":[4.55,3.35]},
 "corredor":{"rota":{"vo":[[0.78,-1.3],[0.75,1.5],[0.80,4.0],[0.55,4.85],[-0.5,5.0]],"davi":[[0.78,-1.3],[0.75,1.5],[0.74,3.2],[0.80,3.95],[1.12,4.05],[1.30,3.72],[1.45,3.35],[1.9,3.2]],"*":[[0.78,-1.3],[0.75,1.5],[0.80,4.0],[0.75,5.9]]},"portas":{"vo":[["cor_porta_vo",0.62,1.0]]},"canto":[0.95,4.35]},
 "cozinha":{"canto":[0.55,1.42]},"davi":{"canto":[3.05,2.55]},"vo":{"portas":{"*":[["vo_porta",0.0,1.0]]},"canto":[3.75,4.20]},"porao":{"canto":[1.35,2.55]},"banheiro":{"canto":[2.36,2.82]},"jardim":{"canto":[-0.45,3.90]},"sotao":{"canto":[2.69,4.35]},
}
grava("paths.json",caminhos)
for c,m in TRECHO.items():
    real=max(sum(math.dist(r[i][:2],r[i+1][:2]) for i in range(len(r)-1)) for r in caminhos[c]["rota"].values())
    assert abs(real-m)<0.2,(c,"a rota tem",round(real,2),"m; acerte TRECHO")
