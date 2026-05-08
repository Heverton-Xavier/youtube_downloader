#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Executável final do YouTube Downloader
"""

import sys
from pathlib import Path

# Adicionar src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Importar a GUI
try:
    from gui import main
except ImportError as e:
    print(f"❌ Erro ao importar: {e}")
    print(f"📁 Caminho procurado: {src_path}")
    print("Verifique se o arquivo gui.py existe na pasta src/")
    input("Pressione Enter para sair...")
    sys.exit(1)

# Executar
if __name__ == "__main__":
    main()