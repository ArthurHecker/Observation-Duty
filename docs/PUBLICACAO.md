# Publicação no Google Play

Do código até a loja. As regras do Google mudam: confira cada etapa no Play Console antes de enviar.

## 1. Gerar o APK e o AAB no seu computador

O servidor de desenvolvimento não tem as ferramentas do Android. O build é feito no seu PC, com as mesmas versões que o Crumbs já usa.

1. **Godot 4.7.2** em `engine/`, com os modelos de exportação do Android em `engine/editor_data/export_templates/4.7.2.stable/`. Se o Crumbs já está
   instalado aí, copie a pasta `engine/` dele.
2. **Android SDK** (plataforma 36, build-tools 36.1.0, NDK 29.0.14206865) e **JDK 17**, indicados no Godot em *Editor > Configurações do editor >
   Exportar > Android*.
3. **APK para testar no celular:** `python tools/build_android.py apk` → `build/android/vigia13-teste.apk`. Usa a chave de depuração do Godot; não
   precisa de mais nada. Instale com `adb install -r` ou mandando o arquivo para o celular.
4. **AAB para a loja:** `python tools/build_android.py aab` → `build/android/vigia13.aab`. Precisa da chave de upload (abaixo).

A cada versão enviada, aumente `version/code` (1, 2, 3…) e `version/name` nos **dois** presets Android de `project/export_presets.cfg`, e
`config/version` em `project/project.godot` (é o número que aparece em Opções).

**Tamanho:** o jogo tem perto de 260 MB, quase tudo imagem e som. No AAB, o Godot põe isso num pacote à parte, instalado junto com o jogo, que não conta no
[limite de 200 MB do módulo principal](https://support.google.com/googleplay/android-developer/answer/9859372); o [limite desse pacote é 1 GB](https://developer.android.com/guide/playcore/asset-delivery).
Acima de 200 MB, a loja avisa quem está na internet do celular antes de baixar. O APK de teste sai com o tamanho todo num arquivo só.

**Nome do pacote:** `com.ackerinteractive.vigia13`. Depois do primeiro envio ele não muda mais. Se o nome do jogo ainda for mudar, mude antes.

### Chave de upload

Ela não existe ainda, e este projeto não cria nenhuma. Uma chave por jogo, fora do repositório:

```
mkdir ../vigia13-keystore
keytool -genkeypair -v -keystore ../vigia13-keystore/vigia13-upload.keystore -alias vigia13 -keyalg RSA -keysize 2048 -validity 10000
```

Grave a senha em `../vigia13-keystore/senha.txt` e guarde uma cópia da pasta em lugar seguro. No Play Console, ative o **Play App Signing**.

## 2. Testar no celular antes de enviar

- **Fluidez:** em Opções, toque cinco vezes no número da versão. Aparece um contador com quadros por segundo, o pior quadro do último meio segundo e a
  memória. A meta é 60 fps na interface e menos de 350 MB. A câmera anda a 14 quadros de propósito.
- **Atalho de teste:** depois dos cinco toques no número da versão, a tela Noites abre tudo, inclusive os finais. Funciona no APK de teste e no navegador; no AAB da loja sai desligado sozinho.
  Para desligar também no navegador, ponha `modo_teste` em `false` em `project/data/game.json`.
- Uma noite inteira com fone de ouvido: o microfone do jogo separa esquerda e direita.
- Receber uma ligação no meio do final Olhos Fechados: a contagem precisa recomeçar, não punir.
- Tablet 4:3 e celular comprido: nada pode ficar atrás do recorte da câmera.

## 3. Ficha da loja

O ícone (512 × 512), a imagem de destaque (1024 × 500) e os prints saem em `build/loja/` com `python3 tools/arte/icone.py`.

| Campo | Português | Inglês |
|---|---|---|
| Nome | Vigia 13 | Watchman 13 |
| Descrição curta | Três noites, onze câmeras, uma casa que muda quando você pisca. | Three nights, eleven cameras, a house that changes when you blink. |

**Descrição longa (português)**

> 1998. A Véu, empresa de saneamento espiritual, está limpando um casarão. São três dias de limpeza. De dia, a equipe reza a casa. De noite, alguém
> precisa olhar as câmeras.
>
> Esse alguém é você.
>
> Decore cada cômodo. Quando algo mudar, reporte: quatro Lavadores saem da van, entram pela porta da frente e resolvem. Cada coisa que você
> deixa passar traz ela um passo mais perto da janela da sua guarita.
>
> • Trinta minutos por noite, e um relógio que só mostra a hora
> • Onze câmeras infravermelhas e mais de 900 aparições, sorteadas a cada noite: nenhuma partida é igual à outra
> • Para reportar, leve a bolinha até o que mudou. Chamado à toa faz a equipe perder tempo
> • Nada pula na tela, mas não encare: o que é olhado por muito tempo percebe você e chega mais perto
> • Ladrões que escolheram a casa errada. Nem todos saem
> • Uma equipe encapuzada que obedece aos seus chamados. Nem sempre voltam todos
> • Câmera fantasma, câmera térmica, microfone e uma caixa que escuta os mortos. O resto é a sua memória
> • Rádio, telefone e interfone: nem todo mundo que bate no portão é gente
> • Um Manual que ganha regras novas a cada noite, e em que nem toda regra é verdade
> • Doze evidências, quatro finais
> • Plantão curto, de quinze minutos, para quem tem pressa
>
> Quem vigia, é vigiado.
>
> Sem anúncios. Sem compras. Funciona sem internet. Jogue com fone de ouvido.

**Descrição longa (inglês)**

> 1998. Véu, a spiritual sanitation company, is cleansing an old house. It takes three days. By day, the crew prays over it. By night, somebody has to
> watch the cameras.
>
> That's you.
>
> Memorize every room. When something changes, report it: four Washers climb out of the van, walk in through the front door and deal with it. Everything
> you miss brings her one step closer to your booth window.
>
> • Thirty minutes a night, and a clock that only shows the hour
> • Eleven infrared cameras and more than 900 apparitions, reshuffled every night: no two runs are alike
> • To report, drag the marker onto what changed. False alarms waste the crew's time
> • Nothing leaps at the screen, but don't stare: what you watch for too long notices you and comes closer
> • Burglars who picked the wrong house. Not all of them leave
> • A hooded crew that answers your calls. Not all of them always come back
> • Ghost camera, thermal camera, microphone and a box that listens to the dead. The rest is up to your memory
> • Radio, phone and intercom: not everyone at the gate is a person
> • A Manual that gains new rules every night, and where not every rule is true
> • Twelve pieces of evidence, four endings
> • Short shifts of fifteen minutes, for when you are in a hurry
>
> Whoever watches is watched.
>
> No ads. No purchases. Works offline. Best with headphones.

As vozes são em português; em inglês o jogo tem legendas. Diga isso na página em inglês.

## 4. Formulários do Play Console

| Formulário | Resposta desta versão |
|---|---|
| Anúncios | Não contém. |
| Segurança dos dados | Não coleta nem compartilha dados. O jogo salva só no aparelho e não usa a internet. |
| Permissões | Só vibração. |
| Público-alvo | 16 anos ou mais. Não marque faixas infantis. |
| Classificação (IARC) | Terror e medo: sim, frequente. Violência: nenhum ataque em cena, mas aparecem corpos de adultos e partes de corpo (mãos, cabeças), sem ferimento aberto. Sangue: algumas cenas, em preto e branco. Crime: invasão e roubo de casa. Sexo, drogas, apostas, palavrão: não. Uma criança aparece, sempre sem ferimento. |
| Política de privacidade | Exige um endereço público, mesmo sem coletar nada. |
| Conteúdo gerado por IA | Os rostos e as vozes foram gerados por IA na produção; o jogo não gera nada na hora. |

Conta pessoal nova precisa de teste fechado com 12 pessoas por 14 dias seguidos antes de pedir produção. Comece cedo.

## 5. Antes de vender

- **Relatório de vídeo da prévia:** na versão web, cada aparelho avisa à própria prévia qual placa de vídeo tem e se a câmera apareceu (vai para `build/conta.jsonl`). Serve para resolver a câmera
  preta no celular. **Antes de abrir o jogo para o público na web,** apague o bloco `conta` de `deploy/web/head.html`. O APK e o AAB não mandam nada.
- **Nome:** pesquise "Vigia 13" no INPI, na Play Store e na App Store.
- **SD-Turbo:** os rostos usam esse modelo. O uso comercial é gratuito abaixo de US$ 1 milhão de receita por ano, com um cadastro no site da Stability AI.
- **Marca Acker** na abertura: desligada. Para ligar, ponha o logo dos jogos (fundo transparente) em `project/assets/ui/marca.png` e mude
  `marca_na_abertura` para `true` em `project/data/game.json`.
- **"Observation Duty"** é só o nome da pasta de trabalho. Não use em lugar público: nem no título, nem na descrição, nem nas palavras-chave.
