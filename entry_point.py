#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Ponto de entrada único para o executável
SOLUÇÃO CORRIGIDA PARA Tkinter
"""

import os
import sys
from pathlib import Path

# Configurar ambiente para Tkinter
os.environ['TK_SILENCE_DEPRECATION'] = '1'

# Adicionar a pasta src ao path
src_path = Path(__file__).parent / "src"
if str(src_path) not in sys.path:
    sys.path.insert(0, str(src_path))

# Importar a GUI com tratamento de erro
try:
    from gui import main
except ImportError as e:
    print(f"❌ Erro ao importar: {e}")
    print(f"📁 Caminho procurado: {src_path}")
    print("\nVerificando se o Tkinter está disponível...")
    
    try:
        import tkinter
        print("✅ Tkinter está instalado!")
    except ImportError as tk_err:
        print(f"❌ Tkinter NÃO está instalado: {tk_err}")
        print("\n💡 SOLUÇÃO: Instale o Tkinter:")
        print("   Windows: python -m pip install tk")
        print("   Linux: sudo apt-get install python3-tk")
        print("   macOS: brew install python-tk")
    
    input("\nPressione Enter para sair...")
    sys.exit(1)

if __name__ == "__main__":
    try:
        print("=" * 50)
        print("🚀 Iniciando YouTube Downloader...")
        print("=" * 50)
        main()
    except Exception as e:
        print(f"\n❌ Erro durante a execução: {e}")
        input("\nPressione Enter para sair...")