import sys
import os
from pathlib import Path

# Adicionar o diretório src ao path do Python
sys.path.insert(0, str(Path(__file__).parent))

from downloader import YouTubeDownloader

def clear_screen():
    """Limpa a tela do terminal"""
    os.system('cls' if os.name == 'nt' else 'clear')

def show_menu():
    """Exibe o menu principal"""
    print("=" * 50)
    print("🎥 YOUTUBE DOWNLOADER - v2.0")
    print("=" * 50)
    print()
    print("MENU PRINCIPAL:")
    print("[1] 📹 Baixar VÍDEO (MP4)")
    print("[2] 🎵 Baixar ÁUDIO (MP3)")
    print("[3] 📋 Gerenciar LISTA de downloads")
    print("[4] 📂 Configurar LOCAL de download")
    print("[5] ❌ Sair")
    print()

def main():
    downloader = YouTubeDownloader()
    
    while True:
        clear_screen()
        show_menu()
        
        try:
            opcao = input("Escolha uma opção (1-5): ").strip()
            
            if opcao == '5':
                print("\n👋 Até mais!")
                break
            
            elif opcao == '4':
                downloader.change_download_path()
                input("\nPressione Enter para continuar...")
                continue
            
            elif opcao == '3':
                from main_lista import menu_lista
                menu_lista(downloader)
                continue
            
            elif opcao in ['1', '2']:
                clear_screen()
                
                print("📎 Digite o link do YouTube (ou 'sair' para voltar):")
                url = input("URL: ").strip()
                
                if url.lower() == 'sair':
                    continue
                
                if not url:
                    print("\n❌ URL não pode estar vazia!")
                    input("\nPressione Enter para continuar...")
                    continue
                
                print("\n🔍 Obtendo informações...")
                info = downloader.get_video_info(url)
                
                if not info:
                    input("\nPressione Enter para continuar...")
                    continue
                
                print("\n📥 Deseja continuar com o download?")
                confirm = input("Digite 's' para confirmar: ").lower()
                
                if confirm != 's':
                    print("\n⏸️  Download cancelado!")
                    input("\nPressione Enter para continuar...")
                    continue
                
                if opcao == '1':
                    downloader.download_video(url)
                else:
                    downloader.download_audio(url)
                
                input("\nPressione Enter para continuar...")
            
            else:
                print("\n❌ Opção inválida!")
                input("\nPressione Enter para continuar...")
            
        except KeyboardInterrupt:
            print("\n\n👋 Programa interrompido!")
            break
        except Exception as e:
            print(f"\n❌ Erro: {str(e)}")
            input("\nPressione Enter para continuar...")

if __name__ == "__main__":
    main()