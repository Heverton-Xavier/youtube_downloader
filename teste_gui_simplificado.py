# teste_gui_simplificado.py
import tkinter as tk
from tkinter import ttk
import sys
from pathlib import Path

print("="*50)
print("🔍 TESTE DO GUI SIMPLIFICADO")
print("="*50)

# Adicionar src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))
print(f"📁 Src path: {src_path}")

try:
    # Tentar importar apenas a classe sem executar
    from gui import YouTubeDownloaderGUI
    print("✅ Classe YouTubeDownloaderGUI importada")
    
    # Criar instância básica
    root = tk.Tk()
    root.withdraw()  # Esconder temporariamente
    print("✅ Root tkinter criado")
    
    # Tentar criar a aplicação
    app = YouTubeDownloaderGUI(root)
    print("✅ App criado")
    
    # Fechar
    root.destroy()
    print("✅ Teste concluído com sucesso!")
    
except Exception as e:
    print(f"❌ ERRO: {e}")
    import traceback
    traceback.print_exc()
    
finally:
    input("\nPressione Enter para sair...")