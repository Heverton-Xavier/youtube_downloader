# launcher.py
import sys
from pathlib import Path

# Adicionar src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Importar a GUI diretamente (sem menu de escolha)
from gui import main

if __name__ == "__main__":
    # Iniciar a GUI diretamente
    main()