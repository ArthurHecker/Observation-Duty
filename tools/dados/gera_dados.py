#!/usr/bin/env python3
"""Fonte dos dados do jogo: escreve project/data/*.json (cômodos, noites, anomalias, eventos, visitantes, regras, evidências)."""
import json, math, os
D = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "project", "data") + os.sep
def grava(nome, obj, linhas=False):
    if linhas and isinstance(obj, list): s="[\n"+",\n".join("\t"+json.dumps(x,ensure_ascii=False) for x in obj)+"\n]\n"
    else: s=json.dumps(obj,ensure_ascii=False,indent="\t")+"\n"
    open(D+nome,"w",encoding="utf-8").write(s)

grava("game.json",{"nome":{"pt_BR":"VIGIA 13","en":"WATCHMAN 13"},"versao":"1.0.0","cor_guarita":True,"vozes":True,"anuncios":False,"marca_na_abertura":False,"modo_teste":True,"fps_camera":14})

# ida: segundos da van até lá. trecho: metros que os Lavadores andam à vista daquela câmera (conferido com paths.json, lá embaixo): o tempo da viagem é
# repartido por ele, para o passo ser o mesmo em todas as câmeras.
com=lambda cam,viz,ida,seg,pai:{"cam":cam,"vizinhos":viz,"ida":ida,"trecho":seg,"pai":pai}
TRECHO={"frente":11.1,"sala":7.6,"corredor":7.2}
grava("rooms.json",{"ordem":["guarita","frente","sala","cozinha","corredor","davi","vo","porao"],"comodos":{
 "guarita":com(0,[],0,0,""),"frente":com(1,["sala","guarita"],3,TRECHO["frente"],"van"),"sala":com(2,["frente","corredor","cozinha"],6,TRECHO["sala"],"frente"),
 "cozinha":com(3,["sala"],8,1.6,"sala"),"corredor":com(4,["sala","vo","davi"],9,TRECHO["corredor"],"sala"),"davi":com(5,["corredor"],11,1.6,"corredor"),
 "vo":com(6,["corredor","porao"],11,1.6,"corredor"),"porao":com(7,["vo"],14,1.6,"vo")}})

# ela, do lado de fora: "passos" diz com quantas coisas erradas ela chega a cada um dos cinco; no vidro (o quinto), vidro_seg segundos. vem/volta: segundos entre um passo e outro.
cerco={"passos":[1,2,3,3,4],"vidro_seg":32,"vem":6,"volta":4,"sem_radio":1.4,"nelson":0.6}
# ocupa: quanto tempo cada acontecimento grande pede só para ele; qualquer/igual: folga entre dois quaisquer e entre dois do mesmo grupo
# respiro: depois de um acontecimento, quanto o sorteio espera para mexer em mais alguma coisa. vazio: o máximo (s) que a casa fica quieta. decora: até quando só muda cômodo que você já olhou.
# alivio: quem perde a mesma noite seguida ganha tantos segundos a mais com ela no vidro, por derrota, até tantas derrotas (no Pesadelo, não).
# vivo_de: a partir de que parte da noite uma coisa pode mudar na sua frente. ela_quarto/ela_comodo: quanto ela fica no quarto e em cada cômodo, na última noite.
comum={"cerco":cerco,"folga":{"grande":26,"qualquer":14,"igual":70},"erros_max":2,"erros_janela":60,"bloqueio":30,"fila_max":3,"por_comodo":2,"respiro":[28,42],"calma":[42,58],"decora":110,"vazio":76,"vivo_de":0.14,"ela_quarto":[110,165],"ela_comodo":[50,75],"ajuste":0.15,"alivio":{"seg":6,"max":3},"segurar_registro":3.0,"zoom_evidencia":2.5,"ferramenta_seg":1.5,"passo_volta":1.5,"fant_dura":16,"fant_recarga":24,"fant_minimo":0.25}
HORA=200                                    # segundos por hora do jogo: cada noite dura 20 minutos
# Os 17 tipos do REPORTAR. A Noite 1 começa só com o que tem explicação (casa velha, bicho, ladrão); às 3h entram os outros.
CEDO=["movimento","sumico","aparicao","abertura","luz","imagem","aparelho","invasor"]; TARDE=["marca","sombra","presenca","fantasma","corpo"]
# intervalo: [a partir de que hora, de, até]: segundos entre uma coisa e outra. forca: [a partir de que hora, leve, estranha, medonha]: quanto cada uma pesa no sorteio.
# teto (cerco): até onde ela chega, por hora. Na Noite 1, até as 3h, ela não passa do poste.
# sorteio: de cada grupo de acontecimentos, entre tantos e tantos por noite (a lista está mais abaixo)
grava("nights.json",{"comum":comum,
 "1":{"data":"22-12-1998","segundos_por_hora":HORA,"intervalo":[["00:00",125,160],["03:00",116,148]],"forca":[["00:00",1,0,0],["03:00",0.25,0.5,0.25],["03:33",0.15,0.4,0.45],["05:00",0.1,0.3,0.6]],"mistura":[0.10,0.50,0.40],"ritmo_lavadores":0.9,"trabalho":[8,12],"max_ativas":5,"cerco":{**cerco,"vidro_seg":30,"teto":[["00:00",2],["03:00",5]]},"cameras":["guarita","frente","sala","cozinha","corredor","vo"],
  "tipos":CEDO,"tipos_depois":{k:"03:00" for k in TARDE},"ferramentas":["registrar"],"alucinacao":99,"ao_vivo":[0,1],"vivo_de":0.55,"ela_anda":False,"visitantes":True,"evidencias":["E1","E2","E3","E4","E12"],
  "sorteio":{"hora333":[1,1],"roubo":[0,1],"visita":[0,1],"voz":[1,2],"telefone":[0,1],"grande":[1,1],"cena":[0,1],"natural":[4,5],"som":[3,4],"truque":[2,3],"recado":[0,1],"conversa":[3,3],"fantasma":[1,1],"historia":[1,1]}},
 "2":{"data":"23-12-1998","segundos_por_hora":HORA,"intervalo":[["00:00",88,114],["03:00",72,96]],"forca":[["00:00",0.45,0.40,0.15],["02:00",0.3,0.4,0.3],["03:00",0.15,0.35,0.50]],"mistura":[0.30,0.45,0.25],"ritmo_lavadores":0.95,"trabalho":[8,12],"max_ativas":7,"cerco":{**cerco,"vidro_seg":30},"cameras":["guarita","frente","sala","cozinha","corredor","davi","vo"],
  "tipos":[*CEDO,*TARDE,"sangue","som"],"ferramentas":["registrar","fant","ir","mic"],"alucinacao":4,"ao_vivo":[2,3],"ela_anda":False,"visitantes":True,"evidencias":["E5","E6","E7","E8","E12"],
  "sorteio":{"hora333":[1,1],"roubo":[1,1],"visita":[2,3],"voz":[1,2],"telefone":[0,1],"grande":[2,2],"cena":[1,2],"natural":[2,3],"som":[3,4],"truque":[2,3],"recado":[0,1],"conversa":[3,3],"fantasma":[3,3],"historia":[3,3]}},
 "3":{"data":"24-12-1998","segundos_por_hora":HORA,"intervalo":[["00:00",112,144],["01:30",92,120],["03:00",76,102]],"forca":[["00:00",0.30,0.40,0.30],["02:00",0.20,0.40,0.40],["03:00",0.10,0.30,0.60]],"mistura":[0.20,0.45,0.35],"ritmo_lavadores":0.95,"trabalho":[8,12],"max_ativas":8,"cerco":{**cerco,"vidro_seg":34},"cameras":["guarita","frente","sala","cozinha","corredor","davi","vo","porao"],
  "tipos":[*CEDO,*TARDE,"sangue","som","interferencia","buraco"],"ferramentas":["registrar","fant","ir","mic","term"],"alucinacao":3,"ao_vivo":[4,6],"ela_anda":True,"visitantes":True,"evidencias":["E9","E10","E11","E12"],"minuto_final":25,
  "sorteio":{"hora333":[1,1],"roubo":[1,2],"visita":[0,1],"voz":[1,2],"telefone":[0,1],"grande":[2,2],"cena":[1,2],"natural":[1,2],"som":[3,4],"truque":[1,2],"recado":[0,1],"conversa":[3,3],"fantasma":[2,3],"historia":[4,4]}},
 "pesadelo":{"vidro_x":0.75,"alucinacao":2,"sem_ajuste":True}})

A=[]
def a(id,comodo,tipo,g,noites,lugar,aceita=(),vivo=False,ev=(),evid=None,ferr=None,depois=None,**k):
    d={"id":id,"comodo":comodo,"tipo":tipo,"aceita":list(aceita),"grav":g,"noites":list(noites),"lugar":lugar if isinstance(lugar,list) else [lugar],"vivo":vivo}
    if ev: d["so_evento"]=list(ev)
    if evid: d["evidencia"]=evid
    if ferr: d["ferramenta"]=ferr
    if depois: d["depois"]=depois
    d.update(k); A.append(d)
T=(1,2,3)
# Frente
a("frente_portao","frente","abertura","M",T,"portao",["movimento"])
a("frente_poste","frente","luz","O",T,"poste")
a("frente_vulto_rua","frente","presenca","S",T,"rua",["aparicao"])
a("frente_pegadas","frente","marca","M",T,"caminho")
a("frente_janela_acesa","frente","luz","M",T,["janela","caminho"],["presenca"])
a("frente_balanco","frente","movimento","M",(2,3),"balanco",["som"],vivo=True)
a("frente_van_vazia","frente","sumico","M",(3,),"van")
a("frente_bandidos","frente","invasor","O",T,"muro",ev=T)
a("frente_anao","frente","movimento","M",T,["anao","gramado"],["aparicao","presenca"],passos=3)
a("frente_sangue","frente","sangue","O",(2,3),"caminho",["aparicao","presenca"])
a("frente_cruzes","frente","aparicao","O",T,"gramado",["presenca"])
a("frente_cova","frente","buraco","O",(3,),"gramado",["movimento","presenca"])
a("frente_velas","frente","aparicao","O",T,"gramado",["luz","presenca"])
a("frente_pneu","frente","movimento","M",T,["balanco","janela"],["presenca","aparicao"])
a("frente_banco_alguem","frente","presenca","M",T,"banco_alp",["aparicao"])
a("frente_escrito","frente","marca","M",T,"varal",["aparicao","presenca"])
a("frente_arvore","frente","presenca","M",T,"arvore",["aparicao"])
a("frente_varal","frente","presenca","O",T,"varal",["aparicao","invasor"])
a("frente_farol","frente","luz","O",T,"farol",[])
a("frente_banco_voa","frente","movimento","O",T,["banco_alp","janela"],["aparicao"],flutua=True)
a("frente_botas","frente","aparicao","M",T,"caminho",["presenca","movimento"])
a("frente_gatos","frente","aparicao","M",T,"gramado",["movimento","presenca"])
a("frente_machado","frente","movimento","S",T,"porta_frente",["aparicao","presenca"])
# Sala
a("sala_poltrona_camera","sala","movimento","M",T,"poltrona")
a("sala_relogio","sala","aparelho","S",T,"relogio")
a("sala_porta_frente","sala","abertura","O",T,"porta")
a("sala_radio","sala","aparelho","M",T,"radio",["som"])
a("sala_cadeira_a_mais","sala","aparicao","M",T,"meio",["movimento"])
a("sala_luz_respira","sala","luz","O",T,"lampada")
a("sala_mulher_sofa","sala","presenca","O",T,["sofa","meio","mesinha"],["aparicao"])
a("sala_croche","sala","sumico","S",T,["sofa","mesinha"])
a("sala_retratos","sala","imagem","M",(2,3),"retratos",["movimento"])
a("sala_louca","sala","movimento","M",(2,3),"cristaleira")
a("sala_livro_visitas","sala","aparicao","M",(1,),"mesinha",ev=(1,),evid="E2")
a("sala_velorio","sala","interferencia","O",(3,),["tudo_sala","meio","sofa","poltrona"],["presenca","aparicao"])
# Cozinha
a("coz_geladeira","cozinha","abertura","O",T,"geladeira",["luz"])
a("coz_cadeira_meio","cozinha","movimento","M",T,"cadeira")
a("coz_mesa_posta","cozinha","aparicao","M",T,"mesa")
a("coz_fogao","cozinha","luz","M",T,["fogao","geladeira"],["abertura"])
a("coz_filtro","cozinha","sumico","M",T,"filtro")
a("coz_bule","cozinha","movimento","S",T,"mesa")
a("coz_agachado","cozinha","presenca","O",(2,3),"geladeira",["abertura","aparicao"])
a("coz_rosto_janela","cozinha","presenca","S",(2,3),"janela",["aparicao"])
a("coz_gavetas","cozinha","abertura","M",(2,3),"pia",["movimento"],vivo=True)
a("coz_faca","cozinha","aparicao","M",(2,3),"mesa")
a("coz_mastigar","cozinha","som","M",(2,3),"som_cozinha",ferr="mic")
a("coz_potes","cozinha","abertura","O",(2,),"geladeira",["luz","aparicao"],ev=(2,),evid="E7")
a("coz_cadeiras_voam","cozinha","movimento","O",T,["cadeira","cadeiras","meio"],["presenca"])
a("coz_armarios","cozinha","abertura","O",T,["pia","guarda"],["movimento"])
a("coz_sangue_pia","cozinha","sangue","M",(2,3),["pia","chao_pia"],["aparicao"])
a("coz_fuligem","cozinha","marca","O",T,["parede","vassoura"],["presenca","aparicao"])
a("coz_facas","cozinha","aparicao","M",(2,3),"porta",["marca","presenca","movimento"])
a("coz_pratos_voam","cozinha","movimento","O",(2,3),["guarda","ar"],["presenca","aparicao"])
a("coz_pinguim","cozinha","movimento","S",T,["mesa","pinguim"],["aparicao"])
a("coz_folhinhas","cozinha","aparicao","M",T,["parede_gel"],["imagem"])
a("coz_ratos","cozinha","aparicao","M",T,["mesa","meio"],["presenca","movimento"])
a("coz_maos_mesa","cozinha","presenca","M",(2,3),["mesa","meio","cadeira"],["aparicao"])
a("coz_mulher_fogao","cozinha","presenca","M",T,["fogao","geladeira"],["aparicao"])
a("coz_cabeca","cozinha","aparicao","O",(2,3),["mesa"],["marca","presenca"])
a("coz_garrafas","cozinha","movimento","M",T,["meio","engradado"],["aparicao"])
a("coz_geladeira_anda","cozinha","movimento","O",(2,3),["geladeira","cadeira","meio","pinguim","porta"],["aparicao"])
a("coz_luz","cozinha","luz","O",T,"lampada")
# Corredor
a("cor_vulto","corredor","presenca","S",T,["fundo","passadeira"],["aparicao"],passos=3)
a("cor_porta_vo","corredor","abertura","O",T,"porta_vo")
a("cor_crucifixo","corredor","movimento","M",T,"crucifixo")
a("cor_maos","corredor","marca","M",T,"parede")
a("cor_quadro","corredor","sumico","S",T,"quadro")
a("cor_riscos","corredor","marca","S",(1,),"rodape",ev=(1,),evid="E3")
a("cor_lampada","corredor","movimento","M",(2,3),["lampada","teto"],["luz","som"],vivo=True)
a("cor_passadeira","corredor","movimento","S",(2,3),"passadeira")
a("cor_passos","corredor","som","S",(2,3),"som_corredor",ferr="mic")
a("cor_teto","corredor","presenca","O",(3,),["teto","fundo"],["aparicao"])
a("cor_frio","corredor","presenca","S",(3,),"frio",ferr="term")
a("cor_sangue_porta","corredor","sangue","M",(2,3),["porta_vo","passadeira"],["aparicao"])
a("cor_arrasto","corredor","sangue","O",(2,3),["passadeira","fundo"],["aparicao","sumico"])
a("cor_cadeira_rodas","corredor","aparicao","O",T,["passadeira","fundo"],["presenca","movimento"],passos=3)
a("cor_mesa_voa","corredor","movimento","O",(2,3),["mesinha","passadeira","fundo"],["presenca"])
a("cor_telefone","corredor","movimento","M",T,["mesinha","passadeira"],["som","aparicao"])
a("cor_quadros","corredor","imagem","S",T,["quadro","quadros"],["imagem","movimento"])
a("cor_espelho","corredor","presenca","M",(2,3),["espelho","passadeira"],["imagem","aparicao"])
a("cor_parede_rosto","corredor","presenca","M",T,["parede","passadeira"],["aparicao","marca"])
a("cor_bola","corredor","aparicao","S",T,["passadeira","fundo"],["movimento","presenca"],passos=3)
a("cor_escrito","corredor","marca","O",(2,3),"parede",["aparicao","presenca"])
a("cor_velas","corredor","aparicao","O",(2,3),["passadeira","fundo","porta_vo"],["luz"])
a("cor_fila","corredor","presenca","O",(2,3),["passadeira","fundo","parede"],["aparicao"])
a("cor_garras","corredor","marca","M",T,"parede",["aparicao","presenca"])
a("cor_agua","corredor","aparicao","O",(2,3),["passadeira","fundo"],["marca"])
a("cor_luz","corredor","luz","O",T,"lampada")
# Davi
a("davi_coelho","davi","movimento","S",(2,3),"coelho")
a("davi_caixinha","davi","aparelho","M",(2,3),"caixinha",["abertura"])
a("davi_mao","davi","presenca","S",(2,3),"debaixo",["aparicao","som"],vivo=True)
a("davi_cavalinho","davi","movimento","M",(2,3),"cavalinho",["som"],vivo=True)
a("davi_guarda_roupa","davi","abertura","M",(2,3),"guarda_roupa",["presenca"])
a("davi_cama","davi","presenca","M",(2,3),["cama","coelho","cubos"],["aparicao"])
a("davi_cubos","davi","aparicao","S",(2,3),"cubos",["movimento"])
a("davi_luz","davi","luz","M",(2,3),"lampada")
a("davi_desenho","davi","aparicao","M",(2,),"parede",["imagem"],ev=(2,),evid="E5")
a("davi_cama_voa","davi","movimento","O",(2,3),["cama","coelho","meio"],["aparicao"],flutua=True)
a("davi_brinquedos","davi","movimento","M",(2,3),["cubos","coelho","trem","bola","meio"],["aparicao"])
a("davi_lousa","davi","marca","S",(2,3),"lousa",["imagem"])
a("davi_garranchos","davi","marca","M",(3,),["parede"],[])
a("davi_janela","davi","presenca","M",(2,3),"janela",["aparicao","invasor"])
a("davi_trem","davi","movimento","S",(2,3),"trem",["som"],vivo=True)
a("davi_guarda_porta","davi","movimento","O",(2,3),["guarda_roupa","caixinha","porta"],["aparicao"])
a("davi_lencol","davi","presenca","O",(2,3),["meio","banquinho"],["aparicao"])
a("davi_pipa","davi","movimento","M",(2,3),["pipa","cama"],["aparicao"],flutua=True)
a("davi_cama_terra","davi","aparicao","M",(2,3),["cama","coelho"],["marca"])
a("davi_coelho_fora","*","aparicao","M",(3,),["coelho","mesa","meio","passadeira"],["movimento"],comodos=["sala","cozinha","corredor","vo","porao"])
# Vó
a("vo_cadeira_balanca","vo","movimento","M",T,"cadeira",["som"],vivo=True,exige_cadeira=True)
a("vo_abajur","vo","luz","O",T,"abajur")
a("vo_cortina","vo","abertura","M",T,"cortina",["movimento"])
a("vo_flores","vo","aparicao","S",T,"flores",["movimento"])
a("vo_chinelos","vo","sumico","S",(1,2),"chinelos",["aparicao"])
a("vo_chinelos_porta","vo","movimento","S",(2,3),"chinelos",["aparicao"])
a("vo_tapete","vo","movimento","M",(1,2),"tapete",["abertura"])
a("vo_pano_luto","vo","imagem","M",T,"retrato",["imagem","sumico"],ev=(1,),evid="E1")
a("vo_ela_sentada","vo","presenca","O",(2,),["cadeira","ela"],["aparicao"],depois="03:40")
a("vo_ela_em_pe","vo","presenca","O",(2,),["tapete","ela"],["aparicao"],ev=(2,))
a("vo_ela_cama","vo","presenca","M",(2,),["cama","ela"],["aparicao"])
a("vo_mancha_rosto","vo","marca","S",(2,3),["parede","retrato"],["imagem"])
a("vo_escrito","vo","marca","O",(2,3),["parede","retrato"])
a("vo_cadeira_volta","vo","movimento","M",(2,),"cadeira",ev=(2,),evid="E6")
a("vo_cadeira_camera","vo","movimento","O",(3,),"cadeira",ev=(3,))
a("vo_alcapao_aberto","vo","abertura","O",(3,),"tapete")
a("vo_1979","vo","interferencia","O",(3,),["tudo_vo","cadeira","tapete"],["presenca"],ev=(3,))
a("vo_calor","vo","presenca","S",(3,),"calor",ferr="term")
a("vo_cadeira_voa","vo","movimento","O",T,["cadeira","tapete"],["aparicao"],flutua=True,exige_cadeira=True)
a("vo_sangue_retrato","vo","sangue","M",(2,3),["parede","retrato"],[])
a("vo_treze","vo","marca","M",T,["parede"],[])
a("vo_velas","vo","aparicao","M",T,["cadeira","tapete","chinelos"],["luz"],exige_cadeira=True)
a("vo_maos","vo","presenca","S",T,["cama","tapete_pe"],["aparicao"])
a("vo_bau","vo","movimento","M",T,["bau","porta"],[])
a("vo_lampada","vo","luz","O",T,["lampada_teto"],["movimento"],vivo=True)
a("vo_quadros","vo","imagem","S",T,"quadros",["imagem"])
a("vo_tres","vo","presenca","O",(2,3),["cadeira","tapete","chinelos","ela"],["aparicao"],exige_cadeira=True)
a("vo_cabelo","vo","aparicao","M",(1,2),["tapete_pe","tapete"],["presenca"])
a("vo_cruz","vo","movimento","S",T,"cruz",["imagem"])
a("vo_colcha_de_pe","vo","presenca","O",T,["cama","tapete","ela"],["aparicao"])
a("vo_pegadas_parede","vo","marca","S",T,["parede"],["presenca"])
# Porão
a("por_velas","porao","luz","M",(3,),"velas")
a("por_tigelas","porao","aparicao","M",(3,),["tigelas","velas"])
a("por_escada","porao","movimento","M",(3,),"escada")
a("por_unhas","porao","marca","S",(3,),"pedra")
a("por_respira","porao","som","S",(3,),"som_porao",ferr="mic")
a("por_quinta_foto","porao","aparicao","M",(3,),"fotos",["imagem"],ev=(3,),evid="E9")
a("por_inquilino","porao","presenca","O",(3,),"poco",["aparicao"])
a("por_cadeira","porao","aparicao","M",(3,),["escada","frente_cam"],["movimento","presenca"])
a("por_sangue","porao","sangue","M",(3,),["chao","balde"],[])
a("por_balde","porao","movimento","M",(3,),["balde","chao"],["aparicao"],flutua=True)
a("por_roda","porao","presenca","O",(3,),["poco","frente_cam","balde","ela"],["aparicao"])
a("por_fotos_viradas","porao","imagem","S",(3,),"fotos",["presenca"])
a("por_mesa_virada","porao","movimento","O",(3,),["tigelas","velas","mesa"])
a("por_escrito","porao","marca","M",(3,),["parede"],[])
a("por_cavalinho","porao","aparicao","M",(3,),["balde","chao"],["movimento"])
a("por_potes","porao","movimento","M",(3,),["prateleira","chao","balde"],["aparicao","sumico"])
a("por_vulto","porao","presenca","M",(3,),["ela","pa"],["aparicao"])
a("por_fechado","porao","movimento","M",(3,),["poco"],["aparicao"])
a("por_pegadas","porao","marca","S",(3,),["chao"],["presenca"])
a("por_luz","porao","luz","O",(3,),"lampada")
# Interferência em qualquer câmera
Q=["frente","sala","cozinha","corredor","davi","vo","porao"]
a("int_repete","*","interferencia","S",(3,),"camera",comodos=Q)
a("int_gira","*","interferencia","M",(3,),"camera",["movimento"],comodos=["sala","cozinha","corredor","davi","vo","porao"])
a("int_rosto_lente","*","interferencia","O",(3,),"camera",["presenca"],comodos=Q)
a("int_dia","*","interferencia","M",(3,),"camera",["luz"],comodos=["frente","sala","cozinha","corredor","davi","vo"])
# Quem anda pela casa (só por evento)
a("ela_anda","*","presenca","O",(3,),"ela",["aparicao"],ev=(3,),especial=True,comodos=Q)
a("lav_quarto","*","presenca","M",(3,),"lavador",["aparicao"],ev=(3,),especial=True,comodos=Q)
a("sala_cracha_azul","sala","presenca","O",(2,),"meio",["aparicao","invasor"],ev=(2,),especial=True)
a("sala_bandidos","sala","invasor","O",(2,3),["meio","porta","poltrona","radio"],ev=(2,3))
a("sala_tv","sala","aparelho","M",T,"tv",["som","interferencia"],vivo=True)
a("sala_tv_rosto","sala","aparelho","M",(2,3),"tv",["presenca","imagem","luz"],vivo=True)
a("sala_poltrona_voa","sala","movimento","O",T,["poltrona1","meio"],["aparicao"],flutua=True)
a("sala_sofa_virado","sala","movimento","O",T,["sofa"],["aparicao"])
a("sala_sangue_quadro","sala","sangue","M",(2,3),["parede","retratos"],[])
a("sala_marca_chao","sala","marca","M",T,["frente_cam"],["presenca"])
a("sala_cortina_alguem","sala","presenca","M",T,["cortina","janela"],["aparicao","invasor"])
a("sala_santo","sala","movimento","S",T,"oratorio",["luz","aparicao"])
a("sala_roca","sala","movimento","M",T,"roca",["som"],vivo=True)
a("sala_casaco","sala","movimento","M",T,["cabideiro","frente_cam"],["presenca","aparicao"])
a("sala_malas","sala","aparicao","M",T,["porta","frente_cam"],[])
a("sala_tapete","sala","corpo","O",T,["tapete","frente_cam","mesa"],["movimento","aparicao"])
a("sala_abajur","sala","luz","M",T,"abajur",[])
a("sala_fios","sala","aparicao","M",(2,3),["ar"],["movimento"])
a("sala_pegadas","sala","marca","M",T,["frente_cam","porta"],["presenca"])
a("sala_tres_lencois","sala","presenca","O",(2,3),["frente_cam","roca","meio"],["aparicao"])
# Só o microfone pega
a("sala_choro","sala","som","M",(2,3),"som_sala",ferr="mic")
a("vo_reza","vo","som","M",(2,3),"som_vo",ferr="mic")
a("davi_canta","davi","som","M",(2,3),"som_davi",ferr="mic")
# Só a câmera fantasma mostra: quem viveu e morreu nesta casa, no lugar em que ficava. Vêm só pela agenda (grupo "fantasma")
FANT=lambda id,c,n,lug,**k: a(id,c,"fantasma","M",n,lug,["presenca","aparicao"],ev=n,ferr="fant",**k)
FANT("vo_fant_olavo","vo",T,["fant_vo","bau"]); FANT("sala_fant_olavo","sala",T,["fant_sala","poltrona1"]); FANT("coz_fant_rosa","cozinha",T,["fant_coz","meio"]); FANT("frente_fant_rosa","frente",T,["fant_frente","caminho"]); FANT("frente_fant_cortejo","frente",T,["fant_frente","caminho"])
FANT("sala_fant_familia","sala",(2,3),["fant_sala","meio","sofa","tapete"]); FANT("cor_fant_doze","corredor",(2,3),["fant_cor","fundo","passadeira"],passos=3); FANT("davi_fant_vo","davi",(2,3),["fant_davi","cama"]); FANT("davi_fant_menina","davi",(2,3),["fant_davi","meio","guarda_roupa"]); FANT("por_fant_vigias","porao",(3,),["fant_por","poco"])
# ── paradas na tela, até alguém reportar ──
a("frente_comprida","frente","presenca","O",(2,3),["rua","muro"]); a("frente_encapuzados","frente","presenca","O",(2,3),["gramado","caminho"]); a("frente_maos_terra","frente","presenca","O",(2,3),"gramado",["buraco"])
a("frente_varal_sumiu","frente","sumico","S",(1,2),"varal"); a("frente_sombra","frente","sombra","M",T,"gramado")
a("sala_sem_rosto","sala","presenca","O",(2,3),["roca","frente_cam"]); a("sala_pendente","sala","presenca","O",(3,),["ar","sofa"]); a("sala_buraco","sala","buraco","O",(3,),["frente_cam","porta"],["presenca"]); a("sala_radio_sumiu","sala","sumico","S",(1,2),"radio")
a("coz_jantar","cozinha","presenca","O",(2,3),["mesa","cadeiras","cadeira"]); a("coz_grita","cozinha","presenca","O",T,"meio"); a("coz_cadeira_sumiu","cozinha","sumico","S",(1,2),"cadeira"); a("coz_sombra","cozinha","sombra","M",T,"mesa"); a("coz_geladeira_funda","cozinha","buraco","O",(3,),"geladeira",["presenca","luz"])
a("cor_comprida","corredor","presenca","O",(2,3),["fundo","passadeira","teto"]); a("cor_meninas","corredor","presenca","M",(1,2),["passadeira","fundo"]); a("cor_ponte","corredor","presenca","O",(2,3),["passadeira","fundo"]); a("cor_buraco","corredor","buraco","O",(3,),["passadeira","fundo"],["presenca"])
a("cor_espelho_sumiu","corredor","sumico","M",(1,2),["espelho","passadeira"]); a("cor_botas","corredor","aparicao","S",(1,2),"passadeira",["presenca","movimento"]); a("cor_sombra","corredor","sombra","M",T,"parede")
a("davi_debaixo","davi","presenca","O",(2,3),["debaixo","meio"]); a("davi_olho","davi","presenca","O",(2,3),"janela"); a("davi_maos_cama","davi","presenca","O",(3,),["cama","coelho","debaixo"]); a("davi_cavalinho_sumiu","davi","sumico","S",(2,3),"cavalinho"); a("davi_sombra","davi","sombra","M",(2,3),"parede")
a("vo_pendente","vo","presenca","O",(2,3),["porta","cruz"]); a("vo_no_canto","vo","presenca","M",T,["canto_vo"]); a("vo_encapuzados","vo","presenca","O",(2,3),["cama","tapete","tapete_pe","ela"]); a("vo_bau_fundo","vo","buraco","O",(3,),"bau",["presenca"]); a("vo_sombra","vo","sombra","M",T,["parede"]); a("vo_costura","vo","aparelho","M",T,["costura","chinelos"],["aparicao"])
a("por_no_canto","porao","presenca","M",(3,),["pa","ela"]); a("por_ponte","porao","presenca","O",(3,),["frente_cam","chao"]); a("por_grita","porao","presenca","O",(3,),["frente_cam","poco","ela"]); a("por_barril","porao","sumico","S",(3,),"barril",["sangue"])
# ela, em pé, num canto da casa: fica ali até alguém reportar (na última noite ela anda sozinha, e isto não vem)
for c,l in (("sala",["ela","canto"]),("cozinha",["ela","meio"]),("corredor",["ela","fundo"]),("vo",["ela","tapete"])): a("ela_relance_"+c,c,"presenca","M",(1,),l)
# ── roubo: quem entra vem só pela agenda (acao "bandidos"), de cômodo em cômodo; o corpo é o que a casa deixa ──
R=lambda id,c,n,lug: a(id,c,"invasor","O",n,lug,ev=n); M_=lambda id,c,n,lug: a(id,c,"corpo","O",n,lug,["invasor"],ev=n)
R("sala_ladrao_tv","sala",T,["tv","porta","frente_cam"]); R("coz_ladrao","cozinha",T,["pia","meio"]); R("cor_ladrao","corredor",T,["mesinha","passadeira"]); R("vo_ladrao","vo",T,["bau","chinelos","tapete"])
M_("sala_ladrao_sofa","sala",T,"sofa"); M_("coz_ladrao_facas","cozinha",(2,3),["meio","cadeira"]); M_("cor_ladrao_teto","corredor",(2,3),["teto","passadeira"]); M_("vo_ladrao_bau","vo",(2,3),"bau"); M_("davi_ladrao_armario","davi",(2,3),"guarda_roupa"); M_("por_ladrao_poco","porao",(3,),["poco","frente_cam"]); M_("frente_ladrao_morto","frente",(2,3),"gramado")
# ── a história da casa: um instante do passado, parado na frente da câmera (historia.txt; as cenas estão em tools/blender/lore_*.py). Vem só pela agenda ──
HIST={}
for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"historia.txt"),encoding="utf-8"):
    if "|" not in l or l[0]=="#": continue
    i,c,t,vale,f,n,lug=[x.strip() for x in l.split("|")]; n=[int(x) for x in n.split()]; a(i,c,t,"O",n,lug.split(),vale.split(),ev=n); HIST[i]=(int(f),n)
# O que mais vale para cada uma: o jogador não pode errar por uma palavra. Marca de gente ou de bicho (mão, pé, unha, letra, rosto) vale como Presença e
# como Aparição; coisa mexida, aberta ou trocada vale pelo que parece na imagem.
VALE={"cor_maos":["presenca","aparicao"],"frente_pegadas":["presenca","aparicao"],"cor_riscos":["presenca","aparicao"],"coz_mesa_posta":["movimento","presenca"],"coz_faca":["movimento","presenca","marca","sangue"],
 "por_unhas":["presenca","aparicao"],"vo_escrito":["presenca","aparicao","imagem"],"por_tigelas":["movimento","presenca"],"sala_livro_visitas":["movimento"],"vo_mancha_rosto":["presenca","aparicao"],
 "davi_desenho":["presenca","marca"],"davi_cubos":["presenca"],"davi_coelho_fora":["presenca"],"sala_porta_frente":["movimento"],"sala_louca":["aparicao","abertura"],"coz_bule":["aparicao"],
 "cor_crucifixo":["imagem"],"cor_quadro":["imagem"],"sala_retratos":["sumico"],"sala_poltrona_camera":["presenca"],"sala_cadeira_a_mais":["presenca"],"vo_cadeira_balanca":["presenca"],
 "vo_cadeira_volta":["presenca"],"vo_cadeira_camera":["presenca","aparicao"],"vo_alcapao_aberto":["movimento","aparicao"],"vo_1979":["imagem","aparicao"],"vo_cortina":["presenca"],
 "por_velas":["aparicao"],"por_escada":["aparicao"],"int_rosto_lente":["aparicao"],"int_dia":["imagem"],"davi_caixinha":["movimento"],"davi_guarda_roupa":["movimento"],
 "davi_cavalinho":["presenca"],"davi_coelho":["presenca"],"frente_balanco":["presenca"],"frente_janela_acesa":["aparicao"],"cor_porta_vo":["movimento"],"cor_lampada":["presenca"],
 "coz_fogao":["aparicao"],"coz_gavetas":["presenca"],"sala_radio":["movimento"],"frente_van_vazia":["presenca"],"cor_frio":["aparicao"],"vo_calor":["aparicao"],"vo_tapete":["aparicao"]}
for d in A:
    d["aceita"]+=[t for t in VALE.get(d["id"],[]) if t not in d["aceita"] and t!=d["tipo"]]
# A regra geral: mão na parede, cadeira no ar e porta que abriu sozinha têm alguém por trás. Quem reporta PRESENÇA não errou.
SEMPRE={"marca":("aparicao","presenca","sangue"),"movimento":("presenca","aparicao"),"abertura":("movimento","presenca"),"sangue":("marca","aparicao","presenca"),"presenca":("aparicao","fantasma"),"fantasma":("presenca","aparicao"),
 "sombra":("presenca","marca","aparicao","fantasma"),"corpo":("presenca","aparicao"),"aparelho":("luz","som","movimento"),"buraco":("abertura","aparicao","marca")}
VALE2={"sala_relogio":"som","sala_tv":"presenca aparicao imagem","coz_fogao":"presenca aparelho","coz_potes":"movimento","coz_agachado":"abertura luz movimento invasor","vo_alcapao_aberto":"marca buraco","davi_guarda_roupa":"aparicao",
 "sala_malas":"movimento presenca","sala_fios":"presenca","por_cavalinho":"presenca","vo_flores":"presenca","sala_livro_visitas":"presenca luz","cor_velas":"presenca","vo_velas":"presenca","por_velas":"presenca","por_quinta_foto":"presenca",
 "davi_lousa":"marca presenca","coz_folhinhas":"marca presenca","vo_chinelos":"marca presenca","cor_agua":"presenca sumico","vo_sangue_retrato":"imagem","sala_sangue_quadro":"imagem",
 "vo_chinelos_porta":"marca sumico","vo_pano_luto":"marca","sala_retratos":"presenca aparicao","por_fotos_viradas":"aparicao movimento","cor_quadro":"movimento","sala_tv_rosto":"som interferencia fantasma","vo_lampada":"som presenca aparicao",
 "coz_mastigar":"presenca","cor_passos":"presenca","por_respira":"presenca","sala_choro":"presenca","vo_reza":"presenca","davi_canta":"presenca","davi_caixinha":"presenca aparicao",
 "int_repete":"imagem","int_gira":"imagem","int_rosto_lente":"imagem","vo_colcha_de_pe":"movimento","coz_maos_mesa":"movimento","sala_cortina_alguem":"movimento sombra",
 "frente_anao":"sumico","frente_banco_voa":"sumico","frente_machado":"sumico","coz_bule":"sumico","coz_pratos_voam":"sumico","coz_pinguim":"sumico","coz_garrafas":"sumico","coz_geladeira_anda":"sumico","davi_brinquedos":"sumico","davi_guarda_porta":"sumico","davi_pipa":"sumico","vo_bau":"sumico","por_escada":"sumico","por_balde":"sumico","sala_casaco":"sumico",
 "coz_fuligem":"sombra","sala_marca_chao":"sombra","frente_janela_acesa":"sombra","cor_vulto":"sombra","por_vulto":"sombra","por_tigelas":"marca sangue","davi_cama_terra":"presenca corpo sumico","davi_debaixo":"corpo","coz_cabeca":"corpo","vo_ela_cama":"movimento corpo","davi_cama":"movimento corpo",
 "cor_telefone":"sumico aparelho","sala_roca":"aparelho","davi_trem":"aparelho","coz_geladeira":"aparelho","vo_costura":"marca presenca","sala_velorio":"imagem corpo",
 "frente_vulto_rua":"invasor","sala_sem_rosto":"invasor","sala_pendente":"corpo","vo_pendente":"corpo","cor_ladrao_teto":"presenca","vo_encapuzados":"invasor","frente_encapuzados":"invasor","coz_jantar":"invasor","cor_meninas":"invasor","vo_no_canto":"invasor","frente_banco_alguem":"invasor","frente_arvore":"invasor","coz_rosto_janela":"invasor","coz_mulher_fogao":"invasor","sala_mulher_sofa":"invasor"}
for d in A:
    for t in [*VALE2.get(d["id"],"").split(),*SEMPRE.get(d["tipo"],())]:
        if t not in d["aceita"] and t!=d["tipo"]: d["aceita"].append(t)
assert not set(VALE2)-{d["id"] for d in A}, set(VALE2)-{d["id"] for d in A}
assert not set(VALE)-{d["id"] for d in A}, set(VALE)-{d["id"] for d in A}
# ── portas que duas câmeras mostram ──
# {porta: {cômodo: [o lugar dela ali, a imagem dela mudada]}}. Ficam fechadas, e mudada é aberta; a do Davi, desde a Noite 2, fica entreaberta para o Corredor, e mudada é
# fechada (a imagem do Corredor é "": quem a fecha de lá já traz a porta na própria imagem).
PORTAS={"frente":{"frente":["porta_frente","frente_porta"],"sala":["porta","sala_porta_frente"]},"vo":{"corredor":["porta_vo","cor_porta_vo"],"vo":["porta","vo_porta"]},"davi":{"corredor":["porta_davi",""],"davi":["porta","davi_porta_fecha"]}}
# Quem mexe em cada uma. A porta é uma só: a câmera do outro lado mostra a mesma mudança ("viz"), e reportar de lá resolve esta aqui. Cena nova que abra ou feche uma delas entra nesta linha.
MEXE={"sala_porta_frente":"frente","sala_bandidos":"frente","sala_ladrao_tv":"frente","cor_porta_vo":"vo","cor_fila":"davi"}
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
for d in A: d["forca"]=HIST[d["id"]][0] if d["id"] in HIST else 1 if d["id"] in F1 else 3 if d["id"] in F3 else 2
for n in "123":                                                    # tudo tem como ser reportado: o tipo está no painel daquela noite, desde o começo ou mais tarde
    tem={1:[*CEDO,*TARDE],2:[*CEDO,*TARDE,"sangue","som"],3:[*CEDO,*TARDE,"sangue","som","interferencia","buraco"]}[int(n)]; fora=[d["id"] for d in A if int(n) in d["noites"] and d["tipo"] not in tem]; assert not fora,(n,fora)
grava("anomalies.json",A,True)
print(len(A),"anomalias"); ids=[x["id"] for x in A]; assert len(set(ids))==len(ids)

# Tudo o que pode acontecer. Nada tem hora fixa: "quando" é a janela em que o sorteio (core/agenda.gd) escolhe a hora. "sempre": vem toda vez,
# só a hora muda (evidências e o que a história não dispensa); com ensina=True, só até acontecer uma vez com aquele jogador. Os outros disputam vaga no grupo deles, pelo peso. grande=True: ninguém vem em
# cima dele (ocupa = segundos). apos/folga: só depois de outro. noite={"3":[...]}: janela diferente naquela noite.
E=[]
def e(id,noites,acao,quando,grupo="",**k): E.append({"id":id,"noites":list(noites),"acao":acao,"quando":list(quando),"grupo":grupo,**k})
# ── as evidências ──
e("E2",(1,),"anomalia",("00:50","02:45"),anomalia="sala_livro_visitas",sempre=True); e("E3",(1,),"anomalia",("03:36","05:10"),anomalia="cor_riscos",sempre=True); e("E1",(1,),"anomalia",("01:00","05:15"),anomalia="vo_pano_luto",sempre=True)
e("E5",(2,),"anomalia",("00:35","04:50"),anomalia="davi_desenho",sempre=True); e("E7",(2,),"anomalia",("00:35","05:10"),anomalia="coz_potes",sempre=True); e("E6",(2,),"anomalia",("00:50","05:10"),anomalia="vo_cadeira_volta",sempre=True)
e("DOZE",(2,),"voz_radio",("00:50","05:05"),"voz",voz="DOZE",dura=20,evidencia="E8",sempre=True,grande=True,ocupa=22)
e("E9",(3,),"anomalia",("00:25","04:50"),anomalia="por_quinta_foto",sempre=True); e("E11",(3,),"saem_cinco",("01:50","04:25"),sempre=True,dura_ate=40)
# ── o que a história não dispensa ──
e("ir",(1,),"libera",("04:00","04:20"),ferramenta="ir",fala="ADEMAR_IR",sempre=True)
e("fant",(1,),"libera",("03:09","03:22"),ferramenta="fant",fala="ADEMAR_FANT",sempre=True); e("cadeira_1",(1,),"anomalia",("03:12","03:32"),"cena",anomalia="vo_cadeira_balanca",sempre=True,ensina=True,apos="fant",folga=25)
e("nelson_1",(1,),"visita",("03:40","05:05"),"visita",visita="nelson_1",sempre=True,ensina=True,grande=True,ocupa=30)
e("nelson_2",(3,),"visita",("01:30","05:00"),"visita",visita="nelson_2",sempre=True,grande=True,ocupa=30)
e("ela_sai",(3,),"ela_sai",("00:50","02:40"),anomalia="vo_cadeira_camera",sempre=True)
e("acorda",(3,),"casa_acorda",("05:05","05:30"),ate="05:58",sempre=True); e("olha",(3,),"fala",("05:50","05:50"),fala="ADEMAR_OLHA",sempre=True); e("escolha",(3,),"escolha",("05:59","05:59"),sempre=True)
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
e("cena_teto",(3,),"anomalia",("00:36","05:20"),"cena",anomalia="cor_teto"); e("cena_agachado",(2,3),"anomalia",("00:36","05:20"),"cena",anomalia="coz_agachado"); e("cena_vulto",(1,2,3),"anomalia",("00:36","05:20"),"cena",anomalia="cor_vulto",noite={"1":["03:36","05:20"]}); e("cena_cadeira",(2,3),"anomalia",("00:36","05:20"),"cena",anomalia="vo_cadeira_balanca")
# ── quem morreu aqui: só a câmera fantasma mostra ──
for i,n in (("vo_fant_olavo",T),("sala_fant_olavo",T),("coz_fant_rosa",T),("frente_fant_rosa",T),("frente_fant_cortejo",T),("sala_fant_familia",(2,3)),("cor_fant_doze",(2,3)),("davi_fant_vo",(2,3)),("davi_fant_menina",(2,3)),("por_fant_vigias",(3,))):
    e("f_"+i,n,"anomalia",("00:36","05:25"),"fantasma",anomalia=i,**({"noite":{"1":["03:36","05:25"]}} if 1 in n else {}),apos="fant",folga=40,peso={"por_fant_vigias":3,"cor_fant_doze":2}.get(i,1))
# ── a história da casa: uma cena na primeira noite (depois das 3h), três na segunda e quatro na última; as que você ainda não viu vêm antes ──
for i,(f,n) in HIST.items(): e("hist_"+i,n,"anomalia",("00:36","05:20"),"historia",anomalia=i,**({"noite":{"1":["03:06","05:15"]}} if 1 in n else {}))
# ── roubo: etapas = [quem a câmera mostra, por quantos segundos]; ninguém chamou a polícia, a casa pega, e o corpo fica onde ela quis ──
# Na Noite 1 ele é a virada: entra depois das duas, e às três em ponto a casa mostra o que é.
e("roubo_1",(1,),"bandidos",("02:08","02:26"),"roubo",quantos=1,etapas=[["frente_bandidos",48],["sala_ladrao_tv",40]],corpo="sala_ladrao_sofa",pega="03:00",demora=7,sempre=True,ensina=True,grande=True,ocupa=150)
B=lambda id,n,q,et,corpo,**k: e(id,n,"bandidos",("00:40","04:40"),"roubo",quantos=q,etapas=[[a,s] for a,s in et],corpo=corpo,grande=True,ocupa=sum(s for _,s in et)+30,**k)
B("roubo_teto",(2,3),2,[("frente_bandidos",45),("sala_bandidos",40)],"cor_ladrao_teto",arrasta=True,peso=1.5); B("roubo_facas",(2,3),1,[("frente_bandidos",45),("coz_ladrao",50)],"coz_ladrao_facas"); B("roubo_bau",(2,3),1,[("frente_bandidos",40),("cor_ladrao",40),("vo_ladrao",45)],"vo_ladrao_bau")
B("roubo_armario",(2,3),1,[("frente_bandidos",45),("cor_ladrao",50)],"davi_ladrao_armario"); B("roubo_velas",(2,3),1,[("frente_bandidos",45),("sala_ladrao_tv",50)],"frente_ladrao_morto"); B("roubo_poco",(3,),2,[("frente_bandidos",40),("sala_bandidos",40),("vo_ladrao",45)],"por_ladrao_poco",peso=1.5)
# ── rádio, telefone, secretária ──
e("reza",(1,2,3),"voz_radio",("00:25","05:30"),"voz",voz="REZA",dura=12,noite={"1":["03:20","05:30"]}); e("reza_2",(2,3),"voz_radio",("00:25","05:30"),"voz",voz="REZA_2",dura=14); e("nomes",(2,3),"voz_radio",("00:50","05:30"),"voz",voz="NOMES",dura=16)
e("doze_2",(3,),"voz_radio",("00:25","05:30"),"voz",voz="DOZE_2",dura=12); e("treze",(1,2,3),"voz_radio",("01:30","05:35"),"voz",voz="TREZE",dura=20,noite={"1":["03:36","05:35"]})
e("tel",(1,2,3),"telefone_tres",("00:25","05:15"),"telefone",noite={"1":["03:45","05:15"]},regra5={"sorteia":[True,True,False]},contra=["333_tel"])
e("celia_1",(1,),"recado",("03:50","05:20"),"recado",fala="CELIA_1",sempre=True,ensina=True); e("celia_2",(2,3),"recado",("00:25","05:20"),"recado",fala="CELIA_2",sempre=True,ensina=True)
# ── quem vem ao portão ──
e("cracha",(2,3),"visita",("00:25","05:15"),"visita",visita="cracha_azul",grande=True,ocupa=30,peso=1.5); e("davi_voz",(2,3),"visita",("00:25","05:15"),"visita",visita="davi_voz",grande=True,ocupa=30,peso=1.5)
e("padeiro",(1,2),"visita",("03:50","05:15"),"visita",visita="padeiro",grande=True,ocupa=30,peso=1.3); e("moca",(1,2,3),"visita",("00:25","05:00"),"visita",visita="moca",grande=True,ocupa=30,peso=1.3,noite={"1":["03:40","05:10"]})
e("celia_porta",(2,3),"visita",("00:25","05:15"),"visita",visita="celia_porta",grande=True,ocupa=30,peso=1.3); e("onze",(3,),"visita",("00:25","05:15"),"visita",visita="onze",grande=True,ocupa=30,peso=2,sempre=True,ensina=True)      # é quem conta a saída: vem sempre, até você ouvir uma vez
# ── o Ademar conta a história aos poucos: duas ou três conversas por noite, e as que você ainda não ouviu vêm antes ──
for n,l in {1:"AGENTES VEU NOME CADEIRA BENZIA QUATRO",2:"47 ROSA DOZE PORAO MENINO MENINOS",3:"POCO OLAVO VIGIAS FUNDOS OLHOS DESCULPA"}.items():
    for k in l.split(): e("h_"+k.lower(),(n,),"fala",("03:12","05:40") if k in ("VEU","NOME","CADEIRA") else ("00:25","02:55") if n==1 else ("00:15","05:40"),"conversa",fala="HIST_"+k)
# ── em volta da guarita: só som, sem nada para reportar. "natural": noite de rua, tem explicação (na Noite 1, até as 3h só vem disto) ──
for k,(som,leg,fo) in {"mato":("passos_mato","S_MATO",0.55),"criancas":("passos_criancas","S_CORRE",0.5),"unhas":("mic_unhas","S_UNHAS",0.35),"assobio":("assobio","S_ASSOBIO",0.4),"molhado":("passo_molhado","S_MOLHADO",0.6),"arrasta":("arrasta","S_ARRASTA_FORA",0.4),"resp":("respiracao_perto","S_RESP_PERTO",0.5),"madeira":("madeira_range","S_MADEIRA",0.7),"chora":("crianca","S_CRIANCA",0.35),"sino":("sino","S_SINO",0.35),"porta":("porta_casa","S_PORTA_CASA",0.5),"correm":("correm","S_CORREM",0.4),"portao":("portao","S_PORTAO",0.3)}.items():
    cedo=k in ("mato","madeira","sino","correm","portao")
    e("som_"+k,(1,2,3),"som",("00:12","05:45"),"natural" if cedo else "som",som=som,legenda=leg,forca=fo,noite={"1":["00:12","02:55"] if cedo else ["03:02","05:45"]})
# ── o equipamento se mexendo sozinho ──
e("troca",(1,2,3),"troca_sozinha",("00:40","05:30"),"truque",noite={"1":["03:36","05:30"]}); e("chuvisco",(1,2,3),"chuvisco",("00:40","05:30"),"truque",dura=2.6,peso=0.7,noite={"1":["00:40","02:55"]}); e("chuvisco_2",(2,3),"chuvisco",("00:40","05:30"),"truque",dura=3.2)
e("lampada",(1,2,3),"lampada",("00:20","05:40"),"truque",dura=5,noite={"1":["00:20","02:55"]}); e("radio_desliga",(1,2,3),"radio_sozinho",("00:40","05:40"),"truque",noite={"1":["00:40","02:55"]})
# Noite 1, antes das 3h: só o que tem explicação. Janela nova que fure a virada para aqui.
ANTES="E1 E2 roubo_1 h_agentes h_benzia h_quatro som_mato som_madeira som_sino som_correm som_portao lampada radio_desliga chuvisco".split()
furo=[x["id"] for x in E if 1 in x["noites"] and x.get("noite",{}).get("1",x["quando"])[0]<"03:00" and x["id"] not in ANTES]; assert not furo,("antes das 3h da Noite 1:",furo)
grava("events.json",E,True); print(len(E),"acontecimentos"); ids=[x["id"] for x in E]; assert len(set(ids))==len(ids)

grava("visitors.json",{
 "nelson_1":{"gente":True,"rosto":"nelson","perguntas":["QUEM","QUER","DOCUMENTO"],"abrir":{},"nao_abrir":{},"evidencia_cam1":True},
 "cracha_azul":{"gente":False,"rosto":"cracha","perguntas":["QUEM","CRACHA","ADEMAR"],"abrir":{"passos":1,"anomalia":"sala_cracha_azul","fala":"ADEMAR_PORTAO"},"nao_abrir":{},"mente":True},
 "davi_voz":{"gente":False,"rosto":"davi","perguntas":["MAE","ANOS","QUER"],"abrir":{"passos":2,"marcas":"maos_pequenas"},"nao_abrir":{"batidas":3}},
 "nelson_2":{"gente":True,"rosto":"nelson_medo","perguntas":["QUEM","JANELA"],"abrir":{"arquivo":"NELSON_VIVO"},"nao_abrir":{"arquivo":"NELSON_CHAPEU","chapeu":35}},
 "padeiro":{"gente":True,"rosto":"padeiro","perguntas":["QUEM","QUER","MORREU"],"abrir":{"passos":-1},"nao_abrir":{}},
 "moca":{"gente":False,"rosto":"moca","perguntas":["QUEM","CARRO","QUER"],"abrir":{"passos":1,"batidas":3},"nao_abrir":{}},
 "celia_porta":{"gente":False,"rosto":"celia_porta","perguntas":["QUEM","DAVI","QUER"],"abrir":{"passos":1,"anomalia":"sala_porta_frente","fala":"ADEMAR_PORTAO"},"nao_abrir":{}},
 "onze":{"gente":True,"rosto":"onze","perguntas":["QUEM","CRACHA","ADEMAR"],"abrir":{"passos":-1},"nao_abrir":{}},
 "comum":{"tempo":25,"perguntas_max":3,"espiar":15}})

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
 "corredor":{"rota":{"vo":[[0.78,-1.3],[0.75,1.5],[0.80,4.0],[0.55,4.85],[-0.5,5.0]],"davi":[[0.78,-1.3],[0.75,1.5],[0.74,3.2],[0.80,3.95],[1.12,4.05],[1.30,3.72],[1.45,3.35],[1.9,3.2]]},"portas":{"vo":[["cor_porta_vo",0.62,1.0]]},"canto":[0.95,4.35]},
 "cozinha":{"canto":[0.55,1.42]},"davi":{"canto":[3.05,2.55]},"vo":{"portas":{"*":[["vo_porta",0.0,1.0]]},"canto":[3.75,4.20]},"porao":{"canto":[1.35,2.55]},
}
grava("paths.json",caminhos)
for c,m in TRECHO.items():
    real=max(sum(math.dist(r[i][:2],r[i+1][:2]) for i in range(len(r)-1)) for r in caminhos[c]["rota"].values())
    assert abs(real-m)<0.2,(c,"a rota tem",round(real,2),"m; acerte TRECHO")
