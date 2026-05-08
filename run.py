#!/usr/bin/env python
"""
Script para executar o YouTube Downloader
"""

import sys
from pathlib import Path

# Adicionar src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

if __name__ == "__main__":
    print("=" * 50)
    print("🎥 YOUTUBE DOWNLOADER")
    print("=" * 50)
    print()
    print("Escolha o modo de execução:")
    print("[1] 🖥️  Interface Gráfica (GUI)")
    print("[2] 📟 Modo Terminal")
    print()
    
    opcao = input("👉 Escolha (1-2): ").strip()
    
    if opcao == '1':
        try:
            from gui import main
            main()
        except ImportError as e:
            print(f"❌ Erro ao carregar GUI: {e}")
            print("Tentando modo terminal...")
            from main import main
            main()
    else:
        try:
            from main import main
            main()
        except ImportError as e:
            print(f"❌ Erro ao carregar modo terminal: {e}")
            input("Pressione Enter para sair...")