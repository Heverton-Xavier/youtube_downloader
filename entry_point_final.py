# entry_point_final.py
import sys
import os
from pathlib import Path

# Forçar o reconhecimento do Tkinter completo
import tkinter
import tkinter.ttk
import tkinter.messagebox
import tkinter.filedialog
import tkinter.simpledialog
import tkinter.colorchooser
import tkinter.font
import tkinter.scrolledtext

# Adicionar src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Importar a GUI
from gui import YouTubeDownloaderGUI

def main():
    root = tkinter.Tk()
    app = YouTubeDownloaderGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()