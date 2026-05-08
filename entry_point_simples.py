#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
Ponto de entrada SUPER SIMPLES para o executável
"""

import sys
import os
from pathlib import Path

# Adicionar src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Importar diretamente
from gui import YouTubeDownloaderGUI
import tkinter as tk

def main():
    root = tk.Tk()
    app = YouTubeDownloaderGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()