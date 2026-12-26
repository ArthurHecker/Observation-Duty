#!/usr/bin/env python3
"""Roda um comando dentro desta pasta do projeto, seja ela qual for. Serve para a fila de render de uma cópia trabalhar por outra:
    py:/caminho/da/copia/tools/na_copia.py <comando> [args]"""
import os, subprocess, sys
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.exit(subprocess.call(sys.argv[1:], cwd=R))
