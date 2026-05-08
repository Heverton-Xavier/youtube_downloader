# diagnostico_qualidade.py
import sys
from pathlib import Path

# Adicionar src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

from downloader import YouTubeDownloader

def diagnosticar_qualidade():
    """Diagnostico completo de qualidade de vídeo"""
    print("="*70)
    print("🔬 DIAGNÓSTICO DE QUALIDADE DE VÍDEO")
    print("="*70)
    
    downloader = YouTubeDownloader()
    
    # URL de teste (use um vídeo que você sabe que tem HD)
    url = input("\n📌 Digite a URL do YouTube para testar: ").strip()
    if not url:
        url = "https://www.youtube.com/watch?v=dQw4w9WgXcQ"
        print(f"   Usando URL padrão: {url}")
    
    print("\n📊 Testando diferentes qualidades:")
    print("-" * 70)
    
    # Testar cada qualidade
    qualidades_teste = ["1080p", "720p", "480p", "360p", "240p", "144p"]
    
    for qualidade in qualidades_teste:
        print(f"\n🎯 TESTANDO QUALIDADE: {qualidade}")
        print("-" * 50)
        
        # Simular download (modo silencioso)
        success = downloader.download_video(url, quality=qualidade, silent=False)
        
        if success:
            print(f"✅ Download com qualidade {qualidade} concluído!")
        else:
            print(f"❌ Falha no download com qualidade {qualidade}")
        
        print("-" * 50)
    
    print("\n" + "="*70)
    print("✅ Diagnóstico concluído! Verifique os resultados acima.")
    print("📁 Pasta de downloads: " + str(downloader.video_path))

if __name__ == "__main__":
    diagnosticar_qualidade()