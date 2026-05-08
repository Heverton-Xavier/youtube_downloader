# main_debug.py
import sys
import traceback
from pathlib import Path

print("="*50)
print("🚀 MAIN DEBUG")
print("="*50)

try:
    # Adicionar src ao path
    src_path = Path(__file__).parent / "src"
    sys.path.insert(0, str(src_path))
    print(f"📁 Src path: {src_path}")
    
    # Verificar se o arquivo gui.py existe
    gui_path = src_path / "gui.py"
    print(f"📁 gui.py existe: {gui_path.exists()}")
    
    if gui_path.exists():
        # Mostrar primeiras linhas do gui.py
        with open(gui_path, 'r', encoding='utf-8') as f:
            linhas = f.readlines()[:10]
            print("📄 Primeiras linhas do gui.py:")
            for i, linha in enumerate(linhas, 1):
                print(f"   {i}: {linha.rstrip()}")
    
    # Importar
    print("\n📦 Importando gui...")
    from gui import main as gui_main
    print("✅ GUI importado com sucesso")
    
    print("\n🎯 Iniciando GUI...")
    gui_main()
    
except Exception as e:
    print(f"\n❌ ERRO: {e}")
    print("\n📋 Traceback completo:")
    traceback.print_exc()
    
finally:
    print("\n" + "="*50)
    input("Pressione Enter para sair...")