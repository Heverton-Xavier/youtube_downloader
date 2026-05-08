# main.py
import sys
from pathlib import Path

# Adicionar src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Importar e executar a GUI
from gui import main

if __name__ == "__main__":
    main()