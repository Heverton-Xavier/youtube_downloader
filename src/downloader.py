import os
import re
import json
import yt_dlp
from pathlib import Path
from datetime import datetime

class YouTubeDownloader:
    def __init__(self):
        # Criar pasta de configuração
        self.config_path = Path(__file__).parent.parent / "config"
        self.config_path.mkdir(parents=True, exist_ok=True)
        
        # Arquivo para salvar o último diretório usado
        self.config_file = self.config_path / "settings.json"
        
        # Carregar configurações
        self.settings = self.load_settings()
        
        # Definir diretório de download com verificação de existência
        saved_path = self.settings.get('download_path', '')
        
        # Verificar se o caminho salvo existe
        if saved_path and Path(saved_path).exists():
            self.download_base = Path(saved_path)
            print(f"📂 Usando caminho salvo: {self.download_base}")
        else:
            # Se não existir, usar Downloads como padrão
            self.download_base = Path.home() / "Downloads"
            print(f"📂 Usando pasta padrão: {self.download_base}")
            # Atualizar configuração
            self.settings['download_path'] = str(self.download_base)
            self.save_settings()
        
        # Definir caminhos
        self.video_path = self.download_base / "YouTube_Videos"
        self.audio_path = self.download_base / "YouTube_Audios"
        
        # Criar pastas com segurança
        self.create_download_folders()
        
        # Lista de downloads
        self.download_list = []
        self.list_file = self.config_path / "download_list.json"
        self.load_list()
    
    def create_download_folders(self):
        """Cria as pastas de download com tratamento de erro"""
        try:
            self.video_path.mkdir(parents=True, exist_ok=True)
            self.audio_path.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            print(f"⚠️ Erro ao criar pastas: {e}")
            # Fallback para Downloads
            self.download_base = Path.home() / "Downloads"
            self.video_path = self.download_base / "YouTube_Videos"
            self.audio_path = self.download_base / "YouTube_Audios"
            self.video_path.mkdir(parents=True, exist_ok=True)
            self.audio_path.mkdir(parents=True, exist_ok=True)
            print(f"📂 Usando fallback: {self.download_base}")
    
    def load_settings(self):
        """Carrega configurações salvas"""
        if self.config_file.exists():
            try:
                with open(self.config_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except:
                return {}
        return {}
    
    def save_settings(self):
        """Salva configurações"""
        with open(self.config_file, 'w', encoding='utf-8') as f:
            json.dump(self.settings, f, indent=2)
    
    def change_download_path(self):
        """Interface para o usuário escolher o caminho (modo terminal)"""
        print("\n" + "="*50)
        print("📂 CONFIGURAR LOCAL DE DOWNLOAD")
        print("="*50)
        print(f"Local atual: {self.download_base}")
        print()
        print("Opções:")
        print("[1] 📁 Usar Downloads do sistema (padrão)")
        print("[2] 📂 Escolher outra pasta")
        print("[3] 💾 Detectar pendrives")
        print("[4] 🔙 Voltar")
        
        opcao = input("\n👉 Escolha: ").strip()
        
        if opcao == '1':
            self.download_base = Path.home() / "Downloads"
            self.update_paths()
            print(f"\n✅ Pasta alterada para: {self.download_base}")
        
        elif opcao == '2':
            self.choose_custom_folder()
        
        elif opcao == '3':
            self.choose_removable_drive()
        
        elif opcao == '4':
            return
        
        else:
            print("\n❌ Opção inválida!")
    
    def choose_custom_folder(self):
        """Escolher pasta personalizada"""
        print("\n📝 Digite o caminho completo da pasta:")
        print("   Exemplo: D:\\MeusDownloads")
        print("   Exemplo: E:\\ (para pendrive)")
        print("   Exemplo: C:\\Users\\hever\\Videos")
        
        caminho = input("\n📂 Caminho: ").strip()
        
        if not caminho:
            print("\n❌ Caminho não fornecido!")
            return
        
        caminho_path = Path(caminho)
        
        # Verificar se o caminho é válido
        try:
            # Tentar criar a pasta se não existir
            caminho_path.mkdir(parents=True, exist_ok=True)
            
            # Testar se consegue escrever
            test_file = caminho_path / "test.txt"
            test_file.touch()
            test_file.unlink()
            
            # Se chegou aqui, o caminho é válido
            self.download_base = caminho_path
            self.update_paths()
            print(f"\n✅ Pasta alterada para: {self.download_base}")
            
        except PermissionError:
            print(f"\n❌ Sem permissão de escrita em: {caminho}")
        except Exception as e:
            print(f"\n❌ Erro: {e}")
    
    def choose_removable_drive(self):
        """Escolher um pendrive da lista"""
        drives = self.detect_removable_drives()
        
        if not drives:
            print("\n❌ Nenhum dispositivo removível encontrado!")
            print("   Verifique se o pendrive está conectado.")
            return
        
        print("\n💾 DISPOSITIVOS REMOVÍVEIS DETECTADOS:")
        print("-" * 50)
        
        for i, drive in enumerate(drives, 1):
            free_space = self.format_bytes(drive['free']) if drive['free'] > 0 else "N/A"
            print(f"{i}. {drive['name']}")
            print(f"   📂 Caminho: {drive['path']}")
            print(f"   💽 Espaço livre: {free_space}")
            print()
        
        print("[0] 🔙 Cancelar")
        
        try:
            escolha = int(input("\n👉 Escolha o dispositivo: "))
            
            if escolha == 0:
                return
            
            if 1 <= escolha <= len(drives):
                drive = drives[escolha - 1]
                
                print(f"\n📁 Dispositivo escolhido: {drive['name']}")
                print("Deseja criar uma pasta específica para os downloads?")
                print("[1] ✅ Sim, criar pasta 'YouTube_Downloads'")
                print("[2] 📁 Usar a raiz do dispositivo")
                print("[3] 🔙 Cancelar")
                
                opcao = input("\n👉 Escolha: ").strip()
                
                if opcao == '1':
                    self.download_base = Path(drive['path']) / "YouTube_Downloads"
                elif opcao == '2':
                    self.download_base = Path(drive['path'])
                else:
                    return
                
                self.update_paths()
                print(f"\n✅ Pasta alterada para: {self.download_base}")
                
                # Verificar espaço livre
                if drive['free'] > 0:
                    free_gb = drive['free'] / (1024**3)
                    if free_gb < 1:
                        print(f"\n⚠️  ATENÇÃO: Apenas {free_gb:.1f}GB livres no dispositivo!")
            else:
                print("\n❌ Opção inválida!")
                
        except ValueError:
            print("\n❌ Digite um número válido!")
        except Exception as e:
            print(f"\n❌ Erro: {e}")
    
    def update_paths(self):
        """Atualiza os paths de vídeo e áudio e salva configuração"""
        self.video_path = self.download_base / "YouTube_Videos"
        self.audio_path = self.download_base / "YouTube_Audios"
        
        # Criar pastas
        try:
            self.video_path.mkdir(parents=True, exist_ok=True)
            self.audio_path.mkdir(parents=True, exist_ok=True)
            
            # Salvar configuração
            self.settings['download_path'] = str(self.download_base)
            self.save_settings()
            
            print(f"\n📁 Vídeos serão salvos em: {self.video_path}")
            print(f"🎵 Áudios serão salvos em: {self.audio_path}")
            return True
            
        except Exception as e:
            print(f"\n❌ Erro ao criar pastas: {e}")
            return False
    
    def detect_removable_drives(self):
        """Detecta unidades removíveis (pendrivers, HDs externos, etc)"""
        drives = []
        
        # Windows
        if os.name == 'nt':
            import string
            from ctypes import windll
            
            drives_list = []
            bitmask = windll.kernel32.GetLogicalDrives()
            
            for letter in string.ascii_uppercase:
                if bitmask & 1:
                    drive_path = f"{letter}:\\"
                    drive_type = windll.kernel32.GetDriveTypeW(drive_path)
                    
                    # DRIVE_REMOVABLE = 2, DRIVE_FIXED = 3
                    if drive_type == 2:  # Unidade removível (pendrive)
                        try:
                            volume_name = self.get_volume_name(drive_path)
                            total, used, free = self.get_drive_space(drive_path)
                            drives.append({
                                'path': drive_path,
                                'name': volume_name or f"Pendrive ({letter})",
                                'type': 'Removível',
                                'free': free,
                                'total': total
                            })
                        except:
                            drives.append({
                                'path': drive_path,
                                'name': f"Pendrive ({letter})",
                                'type': 'Removível',
                                'free': 0,
                                'total': 0
                            })
                    elif drive_type == 3 and letter != 'C':  # Disco fixo não sistema
                        try:
                            volume_name = self.get_volume_name(drive_path)
                            total, used, free = self.get_drive_space(drive_path)
                            drives.append({
                                'path': drive_path,
                                'name': volume_name or f"Disco {letter}",
                                'type': 'HD/SSD',
                                'free': free,
                                'total': total
                            })
                        except:
                            pass
                
                bitmask >>= 1
        
        return drives
    
    def get_volume_name(self, drive_path):
        """Obtém o nome do volume no Windows"""
        if os.name == 'nt':
            import ctypes
            kernel32 = ctypes.windll.kernel32
            volume_name_buffer = ctypes.create_unicode_buffer(1024)
            
            kernel32.GetVolumeInformationW(
                ctypes.c_wchar_p(drive_path),
                volume_name_buffer,
                ctypes.sizeof(volume_name_buffer),
                None, None, None, None, 0
            )
            
            return volume_name_buffer.value
        return None
    
    def get_drive_space(self, path):
        """Obtém espaço livre e total do drive"""
        try:
            if os.name == 'nt':
                import ctypes
                free_bytes = ctypes.c_ulonglong(0)
                total_bytes = ctypes.c_ulonglong(0)
                total_free_bytes = ctypes.c_ulonglong(0)
                
                ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                    ctypes.c_wchar_p(path),
                    ctypes.byref(free_bytes),
                    ctypes.byref(total_bytes),
                    ctypes.byref(total_free_bytes)
                )
                
                return total_bytes.value, (total_bytes.value - total_free_bytes.value), free_bytes.value
            else:
                stat = os.statvfs(path)
                total = stat.f_frsize * stat.f_blocks
                free = stat.f_frsize * stat.f_bavail
                used = total - free
                return total, used, free
        except:
            return 0, 0, 0
    
    def format_bytes(self, bytes):
        """Formata bytes para MB/GB/TB"""
        if bytes == 0:
            return "0 B"
        
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if bytes < 1024.0:
                return f"{bytes:.2f} {unit}"
            bytes /= 1024.0
        return f"{bytes:.2f} PB"
    
    def load_list(self):
        """Carrega a lista de downloads salva"""
        if self.list_file.exists():
            try:
                with open(self.list_file, 'r', encoding='utf-8') as f:
                    self.download_list = json.load(f)
            except:
                self.download_list = []
        else:
            self.download_list = []
    
    def save_list(self):
        """Salva a lista de downloads"""
        with open(self.list_file, 'w', encoding='utf-8') as f:
            json.dump(self.download_list, f, indent=2, ensure_ascii=False)
    
    def download_list_all(self, tipo):
        """Baixa todos os itens da lista"""
        if not self.download_list:
            print("\n📋 Lista vazia!")
            return
        
        print(f"\n📥 Baixando {len(self.download_list)} itens...")
        
        sucessos = 0
        falhas = 0
        
        for i, item in enumerate(self.download_list, 1):
            print(f"\n[{i}/{len(self.download_list)}] Processando: {item['url']}")
            
            try:
                if tipo == '1':
                    resultado = self.download_video(item['url'], silent=True)
                else:
                    resultado = self.download_audio(item['url'], silent=True)
                
                if resultado:
                    item['status'] = 'concluído'
                    sucessos += 1
                    print(f"   ✅ Download concluído!")
                else:
                    item['status'] = 'falha'
                    falhas += 1
                    print(f"   ❌ Falha no download!")
            except Exception as e:
                item['status'] = 'erro'
                falhas += 1
                print(f"   ❌ Erro: {str(e)}")
            
            self.save_list()
        
        print("\n" + "="*50)
        print("📊 RESUMO DO DOWNLOAD")
        print("="*50)
        print(f"✅ Sucessos: {sucessos}")
        print(f"❌ Falhas: {falhas}")
        print("="*50)
    
    def extract_video_id(self, url):
        """Extrai apenas o ID do vídeo, ignorando parâmetros de playlist"""
        patterns = [
            r'(?:youtube\.com\/watch\?v=)([^&]+)',
            r'(?:youtu\.be\/)([^?]+)',
            r'(?:youtube\.com\/embed\/)([^?]+)',
            r'(?:youtube\.com\/shorts\/)([^?]+)',
            r'(?:tiktok\.com\/@[\w.-]+\/video\/(\d+))',
            r'(?:tiktok\.com\/v\/(\d+))',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                return match.group(1)
        return None
    
    def clean_url(self, url):
        """Limpa a URL mantendo compatibilidade com múltiplas plataformas"""
        video_id = self.extract_video_id(url)
        if video_id:
            if 'youtube' in url or 'youtu.be' in url:
                return f"https://www.youtube.com/watch?v={video_id}"
            elif 'tiktok' in url:
                # Para TikTok, mantém a URL original que já funciona
                return url
        
        # Para outras plataformas, retorna a URL original
        return url
    
    def check_ffmpeg(self):
        """Verifica se o FFmpeg está instalado"""
        import shutil
        return shutil.which('ffmpeg') is not None
    
    def get_video_formats(self, url):
        """Obtém todas as qualidades disponíveis para o vídeo"""
        try:
            clean_url = self.clean_url(url)
            if not clean_url:
                return None
            
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(clean_url, download=False)
                formats = info.get('formats', [])
                
            # Filtrar e organizar formatos de vídeo
            video_formats = []
            seen_resolutions = set()
            
            for f in formats:
                # Verificar se é formato de vídeo (tem resolução e codec de vídeo)
                if f.get('height') and f.get('vcodec') != 'none':
                    resolution = f"{f.get('height')}p"
                    ext = f.get('ext', 'mp4').upper()
                    filesize = f.get('filesize', 0) or f.get('filesize_approx', 0)
                    vcodec = f.get('vcodec', 'unknown')
                    acodec = f.get('acodec', 'none')
                    
                    # Determinar codec principal para exibição
                    codec_display = 'unknown'
                    if 'avc1' in vcodec:
                        codec_display = 'H.264'
                    elif 'vp9' in vcodec:
                        codec_display = 'VP9'
                    elif 'av01' in vcodec:
                        codec_display = 'AV1'
                    elif 'hvc1' in vcodec or 'hevc' in vcodec:
                        codec_display = 'H.265'
                    
                    # Evitar duplicatas da mesma resolução
                    if resolution not in seen_resolutions:
                        seen_resolutions.add(resolution)
                        video_formats.append({
                            'resolution': resolution,
                            'height': f.get('height'),
                            'ext': ext,
                            'filesize': filesize,
                            'vcodec': vcodec,
                            'codec_display': codec_display,
                            'acodec': acodec,
                            'has_audio': acodec != 'none',
                            'format_id': f.get('format_id', '')
                        })
            
            # Ordenar por qualidade (maior para menor)
            video_formats.sort(key=lambda x: x['height'], reverse=True)
            
            return video_formats
            
        except Exception as e:
            print(f"Erro ao obter formatos: {e}")
            return None
    
    def detect_platform(self, url):
        """
        Detecta de qual plataforma é a URL
        Retorna o nome da plataforma e se é suportada
        """
        url_lower = url.lower()
        
        if 'youtube.com' in url_lower or 'youtu.be' in url_lower:
            return 'youtube', True
        elif 'tiktok.com' in url_lower:
            return 'tiktok', True
        elif 'vimeo.com' in url_lower:
            return 'vimeo', True
        elif 'dailymotion.com' in url_lower or 'dai.ly' in url_lower:
            return 'dailymotion', True
        elif 'twitch.tv' in url_lower:
            return 'twitch', True
        elif 'instagram.com' in url_lower or 'instagr.am' in url_lower:
            return 'instagram', True
        elif 'twitter.com' in url_lower or 'x.com' in url_lower:
            return 'twitter', True
        elif 'soundcloud.com' in url_lower:
            return 'soundcloud', True
        elif 'reddit.com' in url_lower or 'redd.it' in url_lower:
            return 'reddit', True
        else:
            return 'desconhecida', True  # Confiar no yt-dlp
    
    def get_video_info(self, url):
        """Obtém informações do vídeo sem baixar"""
        try:
            clean_url = self.clean_url(url)
            if not clean_url:
                clean_url = url
            
            print(f"\n🔍 Analisando URL: {clean_url}")
            
            # Detectar plataforma
            platform, supported = self.detect_platform(clean_url)
            if platform != 'desconhecida':
                print(f"📌 Plataforma detectada: {platform.upper()}")
            
            # Configurações básicas
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': False,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(clean_url, download=False)
            
            if info:
                print(f"\n📊 Informações:")
                print(f"📌 Título: {info.get('title', 'N/A')}")
                
                # Tratar duração
                duration = info.get('duration', 0)
                if duration:
                    minutes = duration // 60
                    seconds = duration % 60
                    print(f"⏱️  Duração: {minutes}:{seconds:02d}")
                else:
                    print(f"⏱️  Duração: N/A")
                
                # Uploader
                uploader = info.get('uploader', info.get('channel', info.get('creator', 'N/A')))
                print(f"👤 Por: {uploader}")
                
                # Visualizações
                views = info.get('view_count', 0)
                if views:
                    print(f"👀 Visualizações: {views:,}")
                
                # Data
                upload_date = info.get('upload_date', '')
                if upload_date and len(upload_date) == 8:
                    data = f"{upload_date[6:8]}/{upload_date[4:6]}/{upload_date[0:4]}"
                    print(f"📅 Publicado: {data}")
                
                return info
            else:
                print("\n❌ Não foi possível obter informações")
                return None
                
        except Exception as e:
            print(f"\n❌ Erro: {str(e)}")
            return None
    
    def download_video(self, url, quality=None, video_format=None, silent=False):
        """
        Baixa vídeo - VERSÃO ESTÁVEL para YouTube e TikTok
        """
        try:
            clean_url = self.clean_url(url)
            if not clean_url:
                clean_url = url
            
            if not silent:
                print(f"\n🎬 Processando: {clean_url}")
                
                # Detectar plataforma
                platform, supported = self.detect_platform(clean_url)
                if supported:
                    print(f"📌 Plataforma: {platform.upper()}")
            
            # Verificar FFmpeg
            ffmpeg_available = self.check_ffmpeg()
            if not ffmpeg_available:
                if not silent:
                    print("❌ FFmpeg não encontrado! Instale com: winget install ffmpeg")
                return False
            
            # Obter informações dos formatos
            ydl_opts_info = {
                'quiet': True,
                'no_warnings': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts_info) as ydl:
                try:
                    info = ydl.extract_info(clean_url, download=False)
                    formats = info.get('formats', [])
                    title = info.get('title', 'N/A')
                except Exception as e:
                    if not silent:
                        print(f"❌ Erro: {str(e)}")
                    return False
            
            # Verificar se tem vídeo
            has_video = any(f.get('vcodec') != 'none' for f in formats)
            
            # Se não tem vídeo, baixar só áudio
            if not has_video:
                if not silent:
                    print("🎵 Apenas áudio disponível")
                return self.download_audio(url, silent)
            
            # Determinar qualidade desejada
            target_height = None
            if quality and quality != 'best':
                try:
                    target_height = int(quality.replace('p', ''))
                    if not silent:
                        print(f"\n🎯 Qualidade: {target_height}p")
                except:
                    target_height = None
            
            # Encontrar formatos de vídeo
            video_formats = []
            for f in formats:
                if f.get('vcodec') != 'none' and f.get('height'):
                    video_formats.append({
                        'format_id': f['format_id'],
                        'height': f['height']
                    })
            
            if not video_formats:
                if not silent:
                    print("❌ Nenhum formato de vídeo encontrado!")
                return False
            
            # Ordenar por qualidade
            video_formats.sort(key=lambda x: x['height'], reverse=True)
            
            # Selecionar vídeo
            selected_video = None
            if target_height:
                # Procurar qualidade exata
                exact = [v for v in video_formats if v['height'] == target_height]
                if exact:
                    selected_video = exact[0]
                    if not silent:
                        print(f"✅ Qualidade exata: {target_height}p")
                else:
                    selected_video = video_formats[0]
                    if not silent:
                        print(f"⚠️ Usando melhor qualidade: {selected_video['height']}p")
            else:
                selected_video = video_formats[0]
                if not silent:
                    print(f"📊 Melhor qualidade: {selected_video['height']}p")
            
            video_format_id = selected_video['format_id']
            video_height = selected_video['height']
            
            # Encontrar formatos de áudio
            audio_formats = []
            for f in formats:
                if f.get('acodec') != 'none' and f.get('abr'):
                    audio_formats.append({
                        'format_id': f['format_id'],
                        'abr': f['abr']
                    })
            
            # Construir formato final
            if audio_formats:
                audio_formats.sort(key=lambda x: x['abr'], reverse=True)
                best_audio = audio_formats[0]
                audio_bitrate = best_audio['abr']
                format_spec = f"{video_format_id}+{best_audio['format_id']}"
                if not silent:
                    print(f"✅ Áudio: {audio_bitrate}kbps")
            else:
                format_spec = video_format_id
                if not silent:
                    print("⚠️ Vídeo sem áudio separado")
            
            # Configurar download
            ydl_opts = {
                'format': format_spec,
                'outtmpl': str(self.video_path / '%(title)s.%(ext)s'),
                'progress_hooks': [self.progress_hook] if not silent else [],
                'quiet': silent,
                'no_warnings': silent,
                'merge_output_format': 'mp4',
            }
            
            if not silent:
                print(f"\n⚙️ Iniciando download...")
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                downloaded_info = ydl.extract_info(clean_url, download=True)
                
                if not silent:
                    filesize = downloaded_info.get('filesize', 0) or downloaded_info.get('filesize_approx', 0)
                    filesize_str = self.format_bytes(filesize) if filesize > 0 else "Desconhecido"
                    
                    print(f"\n✅ DOWNLOAD CONCLUÍDO!")
                    print(f"📌 Título: {downloaded_info.get('title', 'N/A')}")
                    print(f"📊 Qualidade: {video_height}p")
                    if audio_formats:
                        print(f"🎵 Áudio: {audio_bitrate}kbps")
                    print(f"💾 Tamanho: {filesize_str}")
                    print(f"📁 Local: {self.video_path}")
                    
                return True
                
        except Exception as e:
            if not silent:
                print(f"\n❌ Erro: {str(e)}")
                import traceback
                traceback.print_exc()
            return False
    
    def download_audio(self, url, silent=False):
        """Baixa áudio em MP3 compatível com CARRO e RÁDIO RELÓGIO"""
        try:
            clean_url = self.clean_url(url)
            if not clean_url:
                if not silent:
                    print("❌ URL inválida!")
                return False
            
            if not silent:
                print(f"\n🎵 Processando: {clean_url}")
            
            ffmpeg_available = self.check_ffmpeg()
            
            # Configurações base
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': str(self.audio_path / '%(title)s.%(ext)s'),
                'progress_hooks': [self.progress_hook] if not silent else [],
                'quiet': silent,
                'no_warnings': silent,
            }
            
            # Se tiver FFmpeg, converte para MP3
            if ffmpeg_available:
                if not silent:
                    print("🎚️ FFmpeg encontrado! Convertendo para MP3...")
                ydl_opts['postprocessors'] = [{
                    'key': 'FFmpegExtractAudio',
                    'preferredcodec': 'mp3',
                    'preferredquality': '128',
                }]
            else:
                # SEM FFmpeg: baixa em formato que funciona no Windows
                if not silent:
                    print("⚠️ FFmpeg não encontrado. Baixando em M4A (compatível com Windows)...")
                ydl_opts['format'] = 'bestaudio[ext=m4a]/bestaudio'
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(clean_url, download=True)
                if not silent:
                    if ffmpeg_available:
                        formato = "MP3"
                        print(f"\n✅ Áudio baixado em MP3!")
                    else:
                        formato = "M4A"
                        print(f"\n✅ Áudio baixado em M4A (formato compatível)!")
                        print("   💡 Para MP3, instale o FFmpeg: winget install ffmpeg")
                    
                    print(f"📌 Título: {info.get('title', 'N/A')}")
                    print(f"📁 Local: {self.audio_path}")
                return True
            
        except Exception as e:
            if not silent:
                print(f"\n❌ Erro ao baixar áudio: {str(e)}")
            return False
    
    def progress_hook(self, d):
        """Hook para mostrar progresso detalhado do download"""
        if d['status'] == 'downloading':
            # Percentual
            percent = d.get('_percent_str', '0%').strip()
            
            # Velocidade
            speed = d.get('_speed_str', 'N/A').strip()
            
            # Tempo estimado
            eta = d.get('_eta_str', 'N/A').strip()
            
            # Tamanho
            downloaded = d.get('downloaded_bytes', 0)
            total = d.get('total_bytes', 0) or d.get('total_bytes_estimate', 0)
            
            if total > 0:
                downloaded_str = self.format_bytes(downloaded)
                total_str = self.format_bytes(total)
                tamanho = f"{downloaded_str} / {total_str}"
            else:
                downloaded_str = self.format_bytes(downloaded)
                tamanho = downloaded_str
            
            # Formatar saída
            print(f"\r📥 {percent} │ Vel: {speed} │ ETA: {eta} │ [{tamanho}]", end='', flush=True)
            
        elif d['status'] == 'finished':
            print(f"\n💾 Download concluído, processando...")
    
    # ===== FUNÇÕES PARA PLAYLIST =====
    def is_playlist(self, url):
        """
        Verifica se a URL é de uma playlist do YouTube
        """
        if not url:
            return False
        
        playlist_patterns = [
            r'(?:youtube\.com\/playlist\?list=)([^&]+)',
            r'(?:youtube\.com\/watch\?v=.*&list=)([^&]+)',
            r'(?:youtu\.be\/.*\?list=)([^&]+)'
        ]
        
        for pattern in playlist_patterns:
            match = re.search(pattern, url)
            if match:
                list_id = match.group(1)
                if list_id.startswith(('PL', 'OL')):
                    return True
        
        return False

    def get_playlist_info(self, url):
        """Obtém informações de uma playlist"""
        try:
            list_match = re.search(r'[&?]list=([^&]+)', url)
            if not list_match:
                return None
            
            playlist_id = list_match.group(1)
            clean_url = f"https://www.youtube.com/playlist?list={playlist_id}"
            
            ydl_opts = {
                'quiet': True,
                'no_warnings': True,
                'extract_flat': True,
            }
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(clean_url, download=False)
                
            if info and 'entries' in info:
                playlist_info = {
                    'title': info.get('title', 'Playlist sem título'),
                    'uploader': info.get('uploader', 'Desconhecido'),
                    'video_count': len(info['entries']),
                    'videos': []
                }
                
                for entry in info['entries']:
                    if entry:
                        playlist_info['videos'].append({
                            'title': entry.get('title', 'Sem título'),
                            'url': f"https://www.youtube.com/watch?v={entry.get('id')}",
                            'duration': entry.get('duration', 0),
                            'index': entry.get('playlist_index', 0)
                        })
                
                return playlist_info
            else:
                return None
                
        except Exception as e:
            print(f"Erro ao obter informações da playlist: {e}")
            return None

    def download_playlist(self, url, quality='best', video_format='mp4', progress_callback=None):
        """
        Baixa todos os vídeos de uma playlist
        """
        try:
            list_match = re.search(r'[&?]list=([^&]+)', url)
            if not list_match:
                return False, "URL inválida para playlist"
            
            playlist_id = list_match.group(1)
            clean_url = f"https://www.youtube.com/playlist?list={playlist_id}"
            
            playlist_info = self.get_playlist_info(clean_url)
            if not playlist_info:
                return False, "Não foi possível obter informações da playlist"
            
            total_videos = playlist_info['video_count']
            sucessos = 0
            falhas = 0
            resultados = []
            
            print(f"\n📋 Playlist: {playlist_info['title']}")
            print(f"📊 Total de vídeos: {total_videos}")
            print(f"🎯 Formato: {video_format.upper()}")
            print("-" * 50)
            
            for i, video in enumerate(playlist_info['videos'], 1):
                titulo = video['title']
                video_url = video['url']
                
                print(f"\n[{i}/{total_videos}] Baixando: {titulo[:50]}...")
                
                if progress_callback:
                    progress_callback(i, total_videos, titulo)
                
                try:
                    success = self.download_video(video_url, quality=quality, video_format=video_format, silent=True)
                    
                    if success:
                        sucessos += 1
                        resultados.append((video_url, True, "Sucesso"))
                        print(f"   ✅ Download concluído")
                    else:
                        falhas += 1
                        resultados.append((video_url, False, "Falha no download"))
                        print(f"   ❌ Falha no download")
                        
                except Exception as e:
                    falhas += 1
                    resultados.append((video_url, False, str(e)))
                    print(f"   ❌ Erro: {str(e)}")
            
            print("\n" + "="*50)
            print("📊 RESUMO DA PLAYLIST")
            print("="*50)
            print(f"✅ Sucessos: {sucessos}/{total_videos}")
            print(f"❌ Falhas: {falhas}/{total_videos}")
            print(f"📁 Local: {self.video_path}")
            
            return True, {
                'total': total_videos,
                'sucessos': sucessos,
                'falhas': falhas,
                'resultados': resultados,
                'playlist_title': playlist_info['title']
            }
            
        except Exception as e:
            return False, str(e)

    def download_playlist_with_format(self, url, quality='best', output_format='video', audio_format='mp3', progress_callback=None):
        """
        Baixa todos os vídeos de uma playlist com formato específico
        output_format: 'video' ou 'audio'
        audio_format: 'mp3', 'm4a', 'wav', 'flac' (para áudio)
        """
        try:
            list_match = re.search(r'[&?]list=([^&]+)', url)
            if not list_match:
                return False, "URL inválida para playlist"
            
            playlist_id = list_match.group(1)
            clean_url = f"https://www.youtube.com/playlist?list={playlist_id}"
            
            playlist_info = self.get_playlist_info(clean_url)
            if not playlist_info:
                return False, "Não foi possível obter informações da playlist"
            
            total_videos = playlist_info['video_count']
            sucessos = 0
            falhas = 0
            resultados = []
            
            print(f"\n📋 Playlist: {playlist_info['title']}")
            print(f"📊 Total de vídeos: {total_videos}")
            print(f"🎯 Formato: {'Vídeo' if output_format == 'video' else f'Áudio ({audio_format.upper()})'}")
            print("-" * 50)
            
            for i, video in enumerate(playlist_info['videos'], 1):
                titulo = video['title']
                video_url = video['url']
                
                print(f"\n[{i}/{total_videos}] Processando: {titulo[:50]}...")
                
                if progress_callback:
                    progress_callback(i, total_videos, titulo)
                
                try:
                    if output_format == 'video':
                        success = self.download_video(video_url, quality=quality, silent=True)
                    else:
                        success = self.download_audio_with_format(video_url, audio_format=audio_format, silent=True)
                    
                    if success:
                        sucessos += 1
                        resultados.append((video_url, True, "Sucesso"))
                        print(f"   ✅ Download concluído")
                    else:
                        falhas += 1
                        resultados.append((video_url, False, "Falha no download"))
                        print(f"   ❌ Falha no download")
                        
                except Exception as e:
                    falhas += 1
                    resultados.append((video_url, False, str(e)))
                    print(f"   ❌ Erro: {str(e)}")
            
            print("\n" + "="*50)
            print("📊 RESUMO DA PLAYLIST")
            print("="*50)
            print(f"✅ Sucessos: {sucessos}/{total_videos}")
            print(f"❌ Falhas: {falhas}/{total_videos}")
            print(f"📁 Local: {self.video_path if output_format == 'video' else self.audio_path}")
            
            return True, {
                'total': total_videos,
                'sucessos': sucessos,
                'falhas': falhas,
                'resultados': resultados,
                'playlist_title': playlist_info['title']
            }
            
        except Exception as e:
            return False, str(e)

    def download_audio_with_format(self, url, audio_format='mp3', silent=False):
        """Baixa apenas o áudio no formato especificado"""
        try:
            clean_url = self.clean_url(url)
            if not clean_url:
                if not silent:
                    print("❌ URL inválida!")
                return False
            
            if not silent:
                print(f"\n🎵 Processando áudio: {clean_url}")
            
            ffmpeg_available = self.check_ffmpeg()
            
            if audio_format in ['mp3', 'wav', 'flac'] and not ffmpeg_available:
                if not silent:
                    print(f"❌ FFmpeg necessário para formato {audio_format.upper()}!")
                    print("   Instale o FFmpeg com: winget install ffmpeg")
                return False
            
            ydl_opts = {
                'format': 'bestaudio/best',
                'outtmpl': str(self.audio_path / '%(title)s.%(ext)s'),
                'progress_hooks': [self.progress_hook] if not silent else [],
                'quiet': silent,
                'no_warnings': silent,
            }
            
            if audio_format == 'mp3':
                if ffmpeg_available:
                    if not silent:
                        print("🎚️ Convertendo para MP3...")
                    ydl_opts['postprocessors'] = [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'mp3',
                        'preferredquality': '128',
                    }]
            elif audio_format == 'm4a':
                if not silent:
                    print("📦 Baixando em M4A (formato original)...")
                ydl_opts['format'] = 'bestaudio[ext=m4a]/bestaudio'
            elif audio_format == 'wav':
                if ffmpeg_available:
                    if not silent:
                        print("🎚️ Convertendo para WAV (qualidade máxima)...")
                    ydl_opts['postprocessors'] = [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'wav',
                    }]
            elif audio_format == 'flac':
                if ffmpeg_available:
                    if not silent:
                        print("🎚️ Convertendo para FLAC (sem perdas)...")
                    ydl_opts['postprocessors'] = [{
                        'key': 'FFmpegExtractAudio',
                        'preferredcodec': 'flac',
                    }]
            else:
                if not silent:
                    print("📦 Baixando em M4A...")
                ydl_opts['format'] = 'bestaudio[ext=m4a]/bestaudio'
            
            with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                info = ydl.extract_info(clean_url, download=True)
                if not silent:
                    print(f"\n✅ Áudio baixado com sucesso!")
                    print(f"📌 Título: {info.get('title', 'N/A')}")
                    print(f"📁 Local: {self.audio_path}")
                return True
            
        except Exception as e:
            if not silent:
                print(f"\n❌ Erro ao baixar áudio: {str(e)}")
            return False


# ===== FUNÇÃO PARA TESTE =====
def test():
    """Função para testar o downloader"""
    downloader = YouTubeDownloader()
    
    # Testar detecção de playlist
    url = "https://www.youtube.com/playlist?list=PLFgquLnL59alCl_2TQvEiD6j7z7qHBs8V"
    if downloader.is_playlist(url):
        print("✅ URL é uma playlist")
        info = downloader.get_playlist_info(url)
        if info:
            print(f"📋 Playlist: {info['title']}")
            print(f"📊 Total: {info['video_count']} vídeos")
    else:
        print("❌ Não é playlist")


if __name__ == "__main__":
    test()