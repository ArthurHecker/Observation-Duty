#!/usr/bin/env python3
"""Gera os arquivos do Android (Windows, Linux ou Mac) com o Godot da pasta engine/:

  build/android/vigia13-teste.apk  -> instalar no celular (assinado com a chave de depuração do Godot)
  build/android/vigia13.aab        -> enviar ao Google Play Console (assinado com a sua chave de upload)

  python tools/build_android.py          -> os dois
  python tools/build_android.py apk      -> só o APK
  python tools/build_android.py aab      -> só o AAB

Antes de cada versão nova para a loja: aumente version/code (1, 2, 3...) e version/name nos dois presets Android de
project/export_presets.cfg.

Precisa, uma vez só (passo a passo em docs/PUBLICACAO.md):
  - engine/ com o Godot 4.7.2 e os modelos de exportação do Android (editor_data/export_templates);
  - Android SDK (plataforma 36, build-tools 36.1.0, NDK 29) e JDK 17, indicados nas Configurações do editor;
  - para o AAB, a chave de upload. Por padrão: ../vigia13-keystore/vigia13-upload.keystore, fora do repositório, com a senha em
    ../vigia13-keystore/senha.txt. Ou as variáveis V13_KEYSTORE, V13_KEYSTORE_ALIAS e V13_KEYSTORE_PASS.
A chave nunca entra no repositório. Este script não cria chave nenhuma."""
import os, shutil, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); PROJECT = os.path.join(ROOT, "project"); OUT = os.path.join(ROOT, "build", "android")
KEYS = os.path.abspath(os.path.join(ROOT, "..", "vigia13-keystore"))
ALVOS = {"apk": ("Android APK (testar no celular)", "vigia13-teste.apk", "--export-debug"), "aab": ("Android (Play Store AAB)", "vigia13.aab", "--export-release")}


def godot():
    # no Windows, o executável principal (não o _console): o Gradle herda a saída e o _console ficaria esperando ela fechar
    for n in ("Godot_v4.7.2-stable_win64.exe", "godot", "Godot_v4.7.2-stable_linux.x86_64"):
        p = os.path.join(ROOT, "engine", n)
        if os.path.isfile(p): return p
    sys.exit("Godot não encontrado em engine/ (rode tools/setup_godot.sh ou baixe o 4.7.2).")


def chave():
    p = os.environ.get("V13_KEYSTORE", os.path.join(KEYS, "vigia13-upload.keystore")); nome = os.environ.get("V13_KEYSTORE_ALIAS", "vigia13"); pw = os.environ.get("V13_KEYSTORE_PASS", ""); s = os.path.join(KEYS, "senha.txt")
    if not pw and os.path.isfile(s): pw = open(s, encoding="utf-8").read().strip()
    if not os.path.isfile(p) or not pw: sys.exit("Chave de upload não encontrada em %s (ou falta a senha). Veja docs/PUBLICACAO.md." % p)
    return {"GODOT_ANDROID_KEYSTORE_RELEASE_PATH": p, "GODOT_ANDROID_KEYSTORE_RELEASE_USER": nome, "GODOT_ANDROID_KEYSTORE_RELEASE_PASSWORD": pw}


def falta_modelo():
    """O modelo de build do Gradle (project/android/, fora do git) é instalado na primeira exportação."""
    v = os.path.join(PROJECT, "android", ".build_version")
    if os.path.isfile(v) and open(v, encoding="utf-8").read().strip().startswith("4.7.2"): return False
    if os.path.isdir(os.path.join(PROJECT, "android")): shutil.rmtree(os.path.join(PROJECT, "android"))
    return True


def main():
    quais = sys.argv[1:] or ["apk", "aab"]; ruins = []
    if any(q not in ALVOS for q in quais): sys.exit("uso: build_android.py [apk] [aab]")
    if not os.path.isdir(os.path.join(PROJECT, "assets", "placas")): sys.exit("Faltam as imagens das câmeras em project/assets/placas.")
    g = godot(); os.makedirs(OUT, exist_ok=True); instala = falta_modelo()
    for q in quais:
        preset, nome, modo = ALVOS[q]; dest = os.path.join(OUT, nome); log = os.path.join(OUT, "export-%s.log" % q); env = dict(os.environ, **(chave() if q == "aab" else {}))
        if os.path.exists(dest): os.remove(dest)
        cmd = [g, "--headless", "--path", PROJECT] + (["--install-android-build-template"] if instala else []) + [modo, preset, dest]; instala = False; print(">> %s: %s" % (q.upper(), nome))
        with open(log, "w", encoding="utf-8", errors="replace") as f: r = subprocess.run(cmd, env=env, stdout=f, stderr=subprocess.STDOUT)
        b = os.path.join(PROJECT, "android", "build"); gw = os.path.join(b, "gradlew.bat" if os.name == "nt" else "gradlew")
        if os.path.isfile(gw): subprocess.run([gw, "--stop"], cwd=b, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)   # o Gradle fica ligado segurando memória
        if r.returncode or not os.path.isfile(dest): ruins.append(q); print("   ERRO: veja %s" % log)
        else: print("   pronto: %s (%.1f MB)" % (dest, os.path.getsize(dest) / 1048576))
    if ruins: sys.exit("FALHOU: " + ", ".join(ruins))


main()
