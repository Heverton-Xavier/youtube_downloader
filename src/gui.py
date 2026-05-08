import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
from pathlib import Path
import sys
from datetime import datetime
import os
import subprocess

# Adicionar src ao path
sys.path.insert(0, str(Path(__file__).parent))
from downloader import YouTubeDownloader


class QualidadeDialog:
    """Janela para escolher qualidade e formato do vídeo"""
    
    def __init__(self, parent, formats, url):
        self.parent = parent
        self.formats = formats
        self.url = url
        self.selected_quality = None
        self.selected_format = 'mp4'
        self.selected_format_id = None
        self.downloader = parent.downloader
        
        self.create_dialog()
    
    def create_dialog(self):
        self.dialog = tk.Toplevel(self.parent.root)
        self.dialog.title("Escolher Qualidade e Formato do Vídeo")
        self.dialog.geometry("700x500")
        self.dialog.transient(self.parent.root)
        self.dialog.grab_set()
        self.dialog.resizable(True, True)
        
        # Configurar estilo moderno
        self.dialog.configure(bg='#f0f0f0')
        
        # Centralizar
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (700 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (500 // 2)
        self.dialog.geometry(f'700x500+{x}+{y}')
        
        # Título
        title_frame = tk.Frame(self.dialog, bg='#0078d4', height=60)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="Escolher Qualidade e Formato do Vídeo", 
                font=('Segoe UI', 14, 'bold'), bg='#0078d4', fg='white').pack(pady=15)
        
        # Frame para seleção de formato
        format_frame = tk.LabelFrame(self.dialog, text="Formato do Vídeo", 
                                     font=('Segoe UI', 10, 'bold'),
                                     bg='white', fg='#0078d4', padx=10, pady=10)
        format_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.format_var = tk.StringVar(value="mp4")
        formatos = [
            ("mp4", "📦 MP4 (Recomendado - Compatível)"),
            ("webm", "🌐 WebM (Compacto)"),
            ("any", "🎯 Qualquer formato")
        ]
        
        for valor, texto in formatos:
            rb = tk.Radiobutton(format_frame, text=texto, variable=self.format_var, 
                               value=valor, bg='white', font=('Segoe UI', 9))
            rb.pack(anchor=tk.W, pady=2)
        
        # Frame da lista
        list_frame = tk.LabelFrame(self.dialog, text="Qualidades Disponíveis", 
                                   font=('Segoe UI', 10, 'bold'),
                                   bg='white', fg='#0078d4', padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Treeview para qualidades
        columns = ('resolucao', 'formato', 'codec', 'audio', 'tamanho')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=12)
        
        self.tree.heading('resolucao', text='Resolução')
        self.tree.heading('formato', text='Formato')
        self.tree.heading('codec', text='Codec')
        self.tree.heading('audio', text='Áudio')
        self.tree.heading('tamanho', text='Tamanho')
        
        self.tree.column('resolucao', width=100)
        self.tree.column('formato', width=80)
        self.tree.column('codec', width=150)
        self.tree.column('audio', width=60)
        self.tree.column('tamanho', width=120)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Preencher lista
        self.populate_list()
        
        # Informação adicional
        info_frame = tk.Frame(self.dialog, bg='#f0f0f0')
        info_frame.pack(fill=tk.X, padx=20, pady=5)
        
        tk.Label(info_frame, text="💡 Dica: MP4 com codec H.264 é compatível com TODOS os players",
                bg='#f0f0f0', fg='#666666', font=('Segoe UI', 9)).pack()
        
        # Botões
        button_frame = tk.Frame(self.dialog, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Button(button_frame, text="Baixar com esta qualidade", 
                 command=self.select_quality, bg='#0078d4', fg='white',
                 font=('Segoe UI', 10, 'bold'), padx=20, pady=8,
                 cursor='hand2', bd=0).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Melhor qualidade (padrão)", 
                 command=self.use_best_quality, bg='#28a745', fg='white',
                 font=('Segoe UI', 10, 'bold'), padx=20, pady=8,
                 cursor='hand2', bd=0).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="Cancelar", 
                 command=self.dialog.destroy, bg='#dc3545', fg='white',
                 font=('Segoe UI', 10, 'bold'), padx=20, pady=8,
                 cursor='hand2', bd=0).pack(side=tk.RIGHT, padx=5)
    
    def populate_list(self):
        """Preenche a lista com as qualidades disponíveis"""
        for fmt in self.formats:
            # Formatar tamanho
            if fmt['filesize'] and fmt['filesize'] > 0:
                tamanho = self.downloader.format_bytes(fmt['filesize'])
            else:
                tamanho = "Desconhecido"
            
            # Informação de áudio
            audio = "✅" if fmt['has_audio'] else "❌"
            
            # Codec
            codec = fmt.get('codec_display', fmt['vcodec'][:15])
            
            # Inserir na treeview, guardando o format_id como tag
            self.tree.insert('', tk.END, values=(
                fmt['resolution'],
                fmt['ext'],
                codec,
                audio,
                tamanho
            ), tags=(fmt['format_id'],))
    
    def select_quality(self):
        """Usuário selecionou uma qualidade na lista"""
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Aviso", "Selecione uma qualidade!", parent=self.dialog)
            return
        
        # Pegar a resolução da linha selecionada
        values = self.tree.item(selected[0])['values']
        resolucao = values[0]
        
        # Guardar o formato selecionado
        self.selected_format = self.format_var.get()
        
        # Guardar também o format_id se disponível
        tags = self.tree.item(selected[0])['tags']
        if tags:
            self.selected_format_id = tags[0]
        else:
            self.selected_format_id = None
        
        self.selected_quality = resolucao
        self.parent.log(f"📊 Qualidade selecionada: {resolucao}", 'info')
        self.parent.log(f"📦 Formato selecionado: {self.selected_format}", 'info')
        if self.selected_format_id:
            self.parent.log(f"🆔 Format ID: {self.selected_format_id}", 'info')
        
        self.dialog.destroy()
    
    def use_best_quality(self):
        """Usuário escolheu a melhor qualidade"""
        self.selected_quality = 'best'
        self.selected_format = self.format_var.get()
        self.selected_format_id = None
        self.dialog.destroy()


class PlaylistMelhoradoDialog:
    """Janela melhorada para download de playlist com seleção de vídeos"""
    
    def __init__(self, parent, playlist_info):
        self.parent = parent
        self.playlist_info = playlist_info
        self.selected_videos = []  # Lista de índices selecionados
        self.select_all_var = tk.BooleanVar(value=True)
        self.result = None
        self.qualities = ["best", "1080p", "720p", "480p", "360p"]
        self.selected_quality = tk.StringVar(value="best")
        
        self.create_dialog()
    
    def create_dialog(self):
        self.dialog = tk.Toplevel(self.parent.root)
        self.dialog.title("Download de Playlist - Seleção de Vídeos")
        self.dialog.geometry("800x600")
        self.dialog.transient(self.parent.root)
        self.dialog.grab_set()
        self.dialog.configure(bg='#f0f0f0')
        
        # Centralizar
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (800 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (600 // 2)
        self.dialog.geometry(f'800x600+{x}+{y}')
        
        # Frame principal
        main_frame = tk.Frame(self.dialog, bg='#f0f0f0')
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Título
        title_frame = tk.Frame(main_frame, bg='#0078d4', height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="📋 Playlist Encontrada", 
                font=('Segoe UI', 14, 'bold'), bg='#0078d4', fg='white').pack(pady=12)
        
        # Informações da playlist
        info_frame = tk.LabelFrame(main_frame, text="Informações", 
                                   font=('Segoe UI', 10, 'bold'),
                                   bg='white', fg='#0078d4', padx=10, pady=10)
        info_frame.pack(fill=tk.X, pady=10)
        
        tk.Label(info_frame, text=f"Título: {self.playlist_info['title']}", 
                bg='white', font=('Segoe UI', 9), wraplength=750, anchor=tk.W).pack(anchor=tk.W)
        tk.Label(info_frame, text=f"Canal: {self.playlist_info['uploader']}", 
                bg='white', font=('Segoe UI', 9), wraplength=750, anchor=tk.W).pack(anchor=tk.W)
        tk.Label(info_frame, text=f"Total de vídeos: {self.playlist_info['video_count']}", 
                bg='white', font=('Segoe UI', 10, 'bold'), fg='#0078d4').pack(anchor=tk.W, pady=(5,0))
        
        # Frame de controles
        control_frame = tk.Frame(main_frame, bg='#f0f0f0')
        control_frame.pack(fill=tk.X, pady=10)
        
        # Checkbox "Selecionar Todos"
        self.select_all_cb = tk.Checkbutton(control_frame, text="Selecionar Todos", 
                                           variable=self.select_all_var,
                                           command=self.toggle_select_all,
                                           bg='#f0f0f0', font=('Segoe UI', 9))
        self.select_all_cb.pack(side=tk.LEFT, padx=5)
        
        tk.Button(control_frame, text="Inverter Seleção", 
                 command=self.invert_selection, bg='#6c757d', fg='white',
                 font=('Segoe UI', 9), padx=10, pady=3,
                 cursor='hand2', bd=0).pack(side=tk.LEFT, padx=5)
        
        tk.Label(control_frame, text="Qualidade:", bg='#f0f0f0', 
                font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=(20,5))
        
        quality_combo = ttk.Combobox(control_frame, textvariable=self.selected_quality,
                                     values=self.qualities, width=15, state='readonly')
        quality_combo.pack(side=tk.LEFT, padx=5)
        
        # Contador de selecionados
        self.selection_label = tk.Label(control_frame, 
                                        text=f"Selecionados: {self.playlist_info['video_count']}/{self.playlist_info['video_count']}",
                                        bg='#f0f0f0', font=('Segoe UI', 9, 'bold'),
                                        fg='#0078d4')
        self.selection_label.pack(side=tk.RIGHT, padx=10)
        
        # Frame da lista com scrollbar
        list_container = tk.Frame(main_frame, bg='white')
        list_container.pack(fill=tk.BOTH, expand=True, pady=5)
        
        # Canvas para scrollbar
        canvas = tk.Canvas(list_container, borderwidth=0, highlightthickness=0, bg='white')
        scrollbar = ttk.Scrollbar(list_container, orient=tk.VERTICAL, command=canvas.yview)
        self.scrollable_frame = tk.Frame(canvas, bg='white')
        
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Preencher lista de vídeos
        self.video_vars = []  # Lista de variáveis BooleanVar para cada vídeo
        self.create_video_list()
        
        # Frame de botões
        button_frame = tk.Frame(main_frame, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(button_frame, text="📥 Baixar Selecionados", 
                 command=self.download_selected, bg='#0078d4', fg='white',
                 font=('Segoe UI', 10, 'bold'), padx=20, pady=8,
                 cursor='hand2', bd=0).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="❌ Cancelar", 
                 command=self.dialog.destroy, bg='#dc3545', fg='white',
                 font=('Segoe UI', 10, 'bold'), padx=20, pady=8,
                 cursor='hand2', bd=0).pack(side=tk.RIGHT, padx=5)
    
    def create_video_list(self):
        """Cria a lista de vídeos com checkboxes"""
        for i, video in enumerate(self.playlist_info['videos']):
            # Frame para cada vídeo
            video_frame = tk.Frame(self.scrollable_frame, bg='white')
            video_frame.pack(fill=tk.X, pady=2, padx=5)
            
            # Checkbox
            var = tk.BooleanVar(value=True)
            self.video_vars.append(var)
            
            # Número do vídeo
            num_label = tk.Label(video_frame, text=f"{i+1:3}.", width=4,
                                bg='white', font=('Segoe UI', 9))
            num_label.pack(side=tk.LEFT)
            
            # Checkbox
            cb = tk.Checkbutton(video_frame, variable=var, bg='white',
                               command=self.update_selection_count)
            cb.pack(side=tk.LEFT)
            
            # Título do vídeo
            titulo = video['title']
            if len(titulo) > 80:
                titulo = titulo[:77] + "..."
            
            title_label = tk.Label(video_frame, text=titulo, anchor=tk.W,
                                   bg='white', font=('Segoe UI', 9))
            title_label.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
            
            # Duração
            duracao = video['duration']
            if duracao:
                minutos = duracao // 60
                segundos = duracao % 60
                duracao_str = f"{minutos}:{segundos:02d}"
            else:
                duracao_str = "N/A"
            
            duration_label = tk.Label(video_frame, text=duracao_str, width=8,
                                      bg='white', font=('Segoe UI', 9))
            duration_label.pack(side=tk.RIGHT, padx=5)
    
    def toggle_select_all(self):
        """Seleciona ou desmarca todos os vídeos"""
        value = self.select_all_var.get()
        for var in self.video_vars:
            var.set(value)
        self.update_selection_count()
    
    def invert_selection(self):
        """Inverte a seleção atual"""
        for var in self.video_vars:
            var.set(not var.get())
        self.update_selection_count()
    
    def update_selection_count(self):
        """Atualiza o contador de vídeos selecionados"""
        selected = sum(1 for var in self.video_vars if var.get())
        total = len(self.video_vars)
        self.selection_label.config(text=f"Selecionados: {selected}/{total}")
        
        # Atualizar checkbox "Selecionar Todos"
        if selected == total:
            self.select_all_var.set(True)
        elif selected == 0:
            self.select_all_var.set(False)
    
    def download_selected(self):
        """Inicia o download dos vídeos selecionados"""
        selected_indices = [i for i, var in enumerate(self.video_vars) if var.get()]
        
        if not selected_indices:
            messagebox.showwarning("Aviso", "Nenhum vídeo selecionado!", parent=self.dialog)
            return
        
        # Preparar resultado
        self.result = {
            'indices': selected_indices,
            'quality': self.selected_quality.get()
        }
        self.dialog.destroy()


class PlaylistDialog:
    """Janela para mostrar informações da playlist e confirmar download (versão original)"""
    
    def __init__(self, parent, playlist_info):
        self.parent = parent
        self.playlist_info = playlist_info
        self.selected_quality = 'best'
        self.result = None
        
        self.create_dialog()
    
    def create_dialog(self):
        self.dialog = tk.Toplevel(self.parent.root)
        self.dialog.title("Download de Playlist")
        self.dialog.geometry("600x500")
        self.dialog.transient(self.parent.root)
        self.dialog.grab_set()
        self.dialog.resizable(True, True)
        self.dialog.configure(bg='#f0f0f0')
        
        # Centralizar
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (500 // 2)
        self.dialog.geometry(f'600x500+{x}+{y}')
        
        # Título
        title_frame = tk.Frame(self.dialog, bg='#0078d4', height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="📋 Download de Playlist", 
                font=('Segoe UI', 14, 'bold'), bg='#0078d4', fg='white').pack(pady=12)
        
        # Informações da playlist
        info_frame = tk.LabelFrame(self.dialog, text="Informações da Playlist", 
                                   font=('Segoe UI', 10, 'bold'),
                                   bg='white', fg='#0078d4', padx=10, pady=10)
        info_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(info_frame, text=f"Título: {self.playlist_info['title']}", 
                bg='white', font=('Segoe UI', 9), wraplength=550, anchor=tk.W).pack(anchor=tk.W, pady=2)
        tk.Label(info_frame, text=f"Canal: {self.playlist_info['uploader']}", 
                bg='white', font=('Segoe UI', 9), wraplength=550, anchor=tk.W).pack(anchor=tk.W, pady=2)
        tk.Label(info_frame, text=f"Total de vídeos: {self.playlist_info['video_count']}", 
                bg='white', font=('Segoe UI', 10, 'bold'), fg='#0078d4').pack(anchor=tk.W, pady=2)
        
        # Frame da lista de vídeos
        list_frame = tk.LabelFrame(self.dialog, text="Vídeos na Playlist", 
                                   font=('Segoe UI', 10, 'bold'),
                                   bg='white', fg='#0078d4', padx=10, pady=10)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Treeview para lista de vídeos
        columns = ('index', 'titulo', 'duracao')
        self.tree = ttk.Treeview(list_frame, columns=columns, show='headings', height=10)
        
        self.tree.heading('index', text='#')
        self.tree.heading('titulo', text='Título')
        self.tree.heading('duracao', text='Duração')
        
        self.tree.column('index', width=50)
        self.tree.column('titulo', width=350)
        self.tree.column('duracao', width=80)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Preencher lista
        self.populate_list()
        
        # Frame de qualidade
        quality_frame = tk.Frame(self.dialog, bg='#f0f0f0')
        quality_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(quality_frame, text="Qualidade para todos os vídeos:", 
                bg='#f0f0f0', font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=5)
        
        self.quality_var = tk.StringVar(value="best")
        qualidades = ["best", "1080p", "720p", "480p", "360p"]
        
        quality_combo = ttk.Combobox(quality_frame, textvariable=self.quality_var, 
                                     values=qualidades, width=15, state='readonly')
        quality_combo.pack(side=tk.LEFT, padx=5)
        
        # Botões
        button_frame = tk.Frame(self.dialog, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Button(button_frame, text="📥 Baixar Playlist", 
                 command=self.start_download, bg='#0078d4', fg='white',
                 font=('Segoe UI', 10, 'bold'), padx=20, pady=8,
                 cursor='hand2', bd=0).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="❌ Cancelar", 
                 command=self.dialog.destroy, bg='#dc3545', fg='white',
                 font=('Segoe UI', 10, 'bold'), padx=20, pady=8,
                 cursor='hand2', bd=0).pack(side=tk.RIGHT, padx=5)
    
    def populate_list(self):
        """Preenche a lista com os vídeos da playlist"""
        for video in self.playlist_info['videos']:
            duracao = video['duration']
            if duracao:
                minutos = duracao // 60
                segundos = duracao % 60
                duracao_str = f"{minutos}:{segundos:02d}"
            else:
                duracao_str = "N/A"
            
            self.tree.insert('', tk.END, values=(
                video['index'],
                video['title'][:60] + '...' if len(video['title']) > 60 else video['title'],
                duracao_str
            ))
    
    def start_download(self):
        """Inicia o download da playlist"""
        self.selected_quality = self.quality_var.get()
        self.dialog.destroy()
        self.result = self.selected_quality


class PlaylistFormatDialog:
    """Janela para escolher formato e qualidade da playlist"""
    
    def __init__(self, parent, playlist_info):
        self.parent = parent
        self.playlist_info = playlist_info
        self.result = None
        self.format_type = 'video'
        self.quality = 'best'
        self.audio_format = 'mp3'
        
        self.create_dialog()
    
    def create_dialog(self):
        self.dialog = tk.Toplevel(self.parent.root)
        self.dialog.title("Opções de Download da Playlist")
        self.dialog.geometry("500x450")
        self.dialog.transient(self.parent.root)
        self.dialog.grab_set()
        self.dialog.resizable(False, False)
        self.dialog.configure(bg='#f0f0f0')
        
        # Centralizar
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (500 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (450 // 2)
        self.dialog.geometry(f'500x450+{x}+{y}')
        
        # Título
        title_frame = tk.Frame(self.dialog, bg='#0078d4', height=50)
        title_frame.pack(fill=tk.X)
        title_frame.pack_propagate(False)
        
        tk.Label(title_frame, text="📋 Opções de Download", 
                font=('Segoe UI', 14, 'bold'), bg='#0078d4', fg='white').pack(pady=12)
        
        # Informações da playlist
        info_frame = tk.LabelFrame(self.dialog, text="Playlist", 
                                   font=('Segoe UI', 10, 'bold'),
                                   bg='white', fg='#0078d4', padx=10, pady=10)
        info_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(info_frame, text=f"Título: {self.playlist_info['title'][:50]}...", 
                bg='white', font=('Segoe UI', 9), wraplength=450, anchor=tk.W).pack(anchor=tk.W, pady=2)
        tk.Label(info_frame, text=f"Vídeos: {self.playlist_info['video_count']}", 
                bg='white', font=('Segoe UI', 10, 'bold'), fg='#0078d4').pack(anchor=tk.W, pady=2)
        
        # Frame para escolher tipo de download
        type_frame = tk.LabelFrame(self.dialog, text="Tipo de Download", 
                                   font=('Segoe UI', 10, 'bold'),
                                   bg='white', fg='#0078d4', padx=10, pady=10)
        type_frame.pack(fill=tk.X, padx=20, pady=10)
        
        self.download_type = tk.StringVar(value="video")
        
        video_radio = tk.Radiobutton(type_frame, text="🎬 Baixar como VÍDEO", 
                                     variable=self.download_type, value="video",
                                     command=self.on_type_change, bg='white',
                                     font=('Segoe UI', 9))
        video_radio.pack(anchor=tk.W, pady=2)
        
        audio_radio = tk.Radiobutton(type_frame, text="🎵 Baixar como ÁUDIO", 
                                     variable=self.download_type, value="audio",
                                     command=self.on_type_change, bg='white',
                                     font=('Segoe UI', 9))
        audio_radio.pack(anchor=tk.W, pady=2)
        
        # Frame para qualidade do vídeo (inicialmente visível)
        self.video_frame = tk.LabelFrame(self.dialog, text="Qualidade do Vídeo", 
                                         font=('Segoe UI', 10, 'bold'),
                                         bg='white', fg='#0078d4', padx=10, pady=10)
        self.video_frame.pack(fill=tk.X, padx=20, pady=10)
        
        tk.Label(self.video_frame, text="Qualidade:", bg='white', 
                font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=5)
        
        self.video_quality = tk.StringVar(value="best")
        video_qualities = ["best", "1080p", "720p", "480p", "360p"]
        
        video_combo = ttk.Combobox(self.video_frame, textvariable=self.video_quality, 
                                   values=video_qualities, width=15, state='readonly')
        video_combo.pack(side=tk.LEFT, padx=5)
        
        tk.Label(self.video_frame, text="(melhor qualidade disponível)", 
                bg='white', font=('Segoe UI', 8)).pack(side=tk.LEFT, padx=5)
        
        # Frame para formato do áudio (inicialmente oculto)
        self.audio_frame = tk.LabelFrame(self.dialog, text="Formato do Áudio", 
                                         font=('Segoe UI', 10, 'bold'),
                                         bg='white', fg='#0078d4', padx=10, pady=10)
        
        tk.Label(self.audio_frame, text="Formato:", bg='white', 
                font=('Segoe UI', 9)).pack(side=tk.LEFT, padx=5)
        
        self.audio_format_var = tk.StringVar(value="mp3")
        audio_formats = ["mp3", "m4a", "wav", "flac"]
        
        audio_combo = ttk.Combobox(self.audio_frame, textvariable=self.audio_format_var, 
                                   values=audio_formats, width=10, state='readonly')
        audio_combo.pack(side=tk.LEFT, padx=5)
        
        tk.Label(self.audio_frame, text="(requer FFmpeg para MP3/WAV/FLAC)", 
                bg='white', font=('Segoe UI', 8)).pack(side=tk.LEFT, padx=5)
        
        # Frame de aviso FFmpeg
        self.ffmpeg_warning = tk.Frame(self.dialog, bg='#f0f0f0')
        self.update_ffmpeg_warning()
        
        # Botões
        button_frame = tk.Frame(self.dialog, bg='#f0f0f0')
        button_frame.pack(fill=tk.X, padx=20, pady=15)
        
        tk.Button(button_frame, text="📥 Iniciar Download", 
                 command=self.start_download, bg='#0078d4', fg='white',
                 font=('Segoe UI', 10, 'bold'), padx=20, pady=8,
                 cursor='hand2', bd=0).pack(side=tk.LEFT, padx=5)
        
        tk.Button(button_frame, text="❌ Cancelar", 
                 command=self.dialog.destroy, bg='#dc3545', fg='white',
                 font=('Segoe UI', 10, 'bold'), padx=20, pady=8,
                 cursor='hand2', bd=0).pack(side=tk.RIGHT, padx=5)
    
    def on_type_change(self):
        """Atualiza interface quando o tipo de download muda"""
        if self.download_type.get() == "video":
            # Para vídeo: mostra frame de vídeo, esconde frame de áudio
            self.audio_frame.pack_forget()
            self.video_frame.pack(fill=tk.X, padx=20, pady=10)
        else:
            # Para áudio: mostra frame de áudio, esconde frame de vídeo
            self.video_frame.pack_forget()
            self.audio_frame.pack(fill=tk.X, padx=20, pady=10)
        self.update_ffmpeg_warning()
    
    def update_ffmpeg_warning(self):
        """Atualiza aviso sobre FFmpeg"""
        # Limpar warning anterior
        for widget in self.ffmpeg_warning.winfo_children():
            widget.destroy()
        
        # Verificar se precisa mostrar aviso
        if self.download_type.get() == "audio" and self.audio_format_var.get() in ['mp3', 'wav', 'flac']:
            if not self.parent.downloader.check_ffmpeg():
                warning_text = "⚠️ FFmpeg não encontrado! Alguns formatos podem não funcionar."
                bg_color = '#fff3cd'
                fg_color = '#856404'
            else:
                warning_text = "✅ FFmpeg OK - Conversão disponível"
                bg_color = '#d4edda'
                fg_color = '#155724'
            
            warning_label = tk.Label(self.ffmpeg_warning, text=warning_text,
                                     background=bg_color, foreground=fg_color,
                                     font=('Segoe UI', 9), pady=5)
            warning_label.pack(fill=tk.X, padx=20, pady=5)
            self.ffmpeg_warning.pack(fill=tk.X)
        else:
            self.ffmpeg_warning.pack_forget()
    
    def start_download(self):
        """Inicia o download com as opções escolhidas"""
        self.result = {
            'type': self.download_type.get(),
            'quality': self.video_quality.get() if self.download_type.get() == "video" else None,
            'audio_format': self.audio_format_var.get() if self.download_type.get() == "audio" else None
        }
        self.dialog.destroy()


class YouTubeDownloaderGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("YouTube Downloader v2.0")
        self.root.geometry("950x800")
        self.root.resizable(True, True)
        
        # Configurar estilo
        self.setup_styles()
        
        # Inicializar downloader
        self.downloader = YouTubeDownloader()
        
        # Variáveis de controle
        self.download_thread = None
        self.convert_thread = None
        self.current_tab = None
        self.available_qualities = []
        
        # Inicializar atributos
        self.list_status = None
        self.folder_status = None
        self.list_count_label = None
        self.progress_var = None
        self.progress_label = None
        self.speed_label = None
        self.eta_label = None
        self.size_label = None
        self.url_entry = None
        self.video_btn = None
        self.quality_btn = None
        self.audio_btn = None
        self.cancel_btn = None
        self.info_labels = {}
        self.list_tree = None
        self.drives_tree = None
        self.log_text = None
        self.ffmpeg_status = None
        self.current_path_label = None
        self.stats_labels = {}
        self.thumbnail_label = None
        self.qualities_container = None
        self.percent_canvas = None
        
        # Atributos do conversor
        self.convert_file_list = []
        self.convert_tree = None
        self.convert_progress = None
        self.convert_status = None
        self.format_filter_var = None
        self.output_format_var = None
        self.quality_var = None
        self.keep_original_var = None
        
        # Criar interface
        self.create_widgets()
        
        # Centralizar janela
        self.center_window()
        
        # Configurar fechamento
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)
    
    def setup_styles(self):
        """Configura estilos da interface"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Cores
        self.bg_color = '#f5f5f5'
        self.fg_color = '#333333'
        self.accent_color = '#0078d4'
        self.success_color = '#28a745'
        self.error_color = '#dc3545'
        self.warning_color = '#ffc107'
        
        # Configurar cores da janela
        self.root.configure(bg=self.bg_color)
        
        # Estilos personalizados
        style.configure('Title.TLabel', 
                       font=('Segoe UI', 16, 'bold'),
                       background=self.bg_color,
                       foreground=self.accent_color)
        
        style.configure('Header.TLabel',
                       font=('Segoe UI', 12, 'bold'),
                       background=self.bg_color,
                       foreground=self.fg_color)
        
        style.configure('Status.TLabel',
                       font=('Segoe UI', 9),
                       background=self.bg_color,
                       foreground='#666666')
        
        style.configure('Success.TLabel',
                       font=('Segoe UI', 9),
                       background=self.bg_color,
                       foreground=self.success_color)
        
        style.configure('Error.TLabel',
                       font=('Segoe UI', 9),
                       background=self.bg_color,
                       foreground=self.error_color)
        
        style.configure('TNotebook', background=self.bg_color)
        style.configure('TNotebook.Tab', padding=[10, 5], font=('Segoe UI', 9))
    
    def center_window(self):
        """Centraliza a janela na tela"""
        self.root.update_idletasks()
        width = self.root.winfo_width()
        height = self.root.winfo_height()
        x = (self.root.winfo_screenwidth() // 2) - (width // 2)
        y = (self.root.winfo_screenheight() // 2) - (height // 2)
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def create_widgets(self):
        """Cria todos os widgets da interface"""
        # Frame principal
        main_frame = tk.Frame(self.root, bg=self.bg_color)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # Título
        title_frame = tk.Frame(main_frame, bg=self.bg_color)
        title_frame.pack(fill=tk.X, pady=(0, 10))
        
        title_label = tk.Label(title_frame, 
                              text="YouTube Downloader", 
                              font=('Segoe UI', 18, 'bold'),
                              bg=self.bg_color,
                              fg=self.accent_color)
        title_label.pack(side=tk.LEFT)
        
        # Status do FFmpeg
        self.ffmpeg_status = tk.Label(title_frame, 
                                      text="", 
                                      font=('Segoe UI', 9),
                                      bg=self.bg_color)
        self.ffmpeg_status.pack(side=tk.RIGHT)
        self.update_ffmpeg_status()
        
        # Notebook (abas)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True)
        
        # Criar as abas
        self.create_single_download_tab()
        self.create_list_download_tab()
        self.create_converter_tab()
        self.create_settings_tab()
        self.create_status_tab()
        
        # Criar barra de status
        self.create_status_bar(main_frame)
    
    def create_single_download_tab(self):
        """Cria a aba de download individual com interface moderna"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(tab, text="🎬 Download Individual")
        
        # Canvas para scroll
        canvas = tk.Canvas(tab, bg=self.bg_color, highlightthickness=0)
        scrollbar = ttk.Scrollbar(tab, orient=tk.VERTICAL, command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.bg_color)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # ===== CARD: URL =====
        url_card = tk.Frame(scrollable_frame, bg='white', relief='flat', bd=1, 
                           highlightbackground='#e0e0e0', highlightthickness=1)
        url_card.pack(fill=tk.X, padx=20, pady=(20, 10))
        
        # Título do card
        url_title = tk.Label(url_card, text="🔗 LINK DO VÍDEO", font=('Segoe UI', 11, 'bold'), 
                             bg='white', fg=self.accent_color)
        url_title.pack(anchor=tk.W, padx=15, pady=(15, 10))
        
        # Frame para entrada da URL
        url_frame = tk.Frame(url_card, bg='white')
        url_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        # Campo de URL com placeholder
        self.url_entry = tk.Entry(url_frame, font=('Segoe UI', 10), bd=1, 
                                  relief='solid', highlightthickness=1,
                                  highlightcolor=self.accent_color)
        self.url_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10), ipady=8)
        self.url_entry.insert(0, "https://www.youtube.com/watch?v=...")
        self.url_entry.bind('<FocusIn>', lambda e: self.clear_placeholder())
        self.url_entry.bind('<FocusOut>', lambda e: self.set_placeholder())
        self.url_entry.bind('<Return>', lambda e: self.get_video_info())
        
        # Botões de ação da URL
        btn_frame = tk.Frame(url_frame, bg='white')
        btn_frame.pack(side=tk.RIGHT)
        
        # Botão Colar
        paste_btn = tk.Button(btn_frame, text="📋 COLAR", font=('Segoe UI', 9, 'bold'),
                             bg='#f0f0f0', fg='#333333', bd=0, padx=15, pady=5,
                             cursor='hand2', command=self.paste_url)
        paste_btn.pack(side=tk.LEFT, padx=2)
        
        # Botão Limpar
        clear_btn = tk.Button(btn_frame, text="🗑️ LIMPAR", font=('Segoe UI', 9, 'bold'),
                             bg='#f0f0f0', fg='#333333', bd=0, padx=15, pady=5,
                             cursor='hand2', command=self.clear_url)
        clear_btn.pack(side=tk.LEFT, padx=2)
        
        # Botão Obter Informações
        info_btn = tk.Button(url_card, text="🔍 OBTER INFORMAÇÕES", font=('Segoe UI', 10, 'bold'),
                            bg=self.accent_color, fg='white', bd=0, padx=20, pady=8,
                            cursor='hand2', command=self.get_video_info)
        info_btn.pack(pady=(0, 15))
        
        # ===== CARD: INFORMAÇÕES DO VÍDEO =====
        info_card = tk.Frame(scrollable_frame, bg='white', relief='flat', bd=1, 
                            highlightbackground='#e0e0e0', highlightthickness=1)
        info_card.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Título do card
        info_title = tk.Label(info_card, text="📊 INFORMAÇÕES DO VÍDEO", font=('Segoe UI', 11, 'bold'),
                             bg='white', fg=self.accent_color)
        info_title.pack(anchor=tk.W, padx=15, pady=(15, 10))
        
        # Frame para conteúdo (thumbnail + informações)
        content_frame = tk.Frame(info_card, bg='white')
        content_frame.pack(fill=tk.BOTH, expand=True, padx=15, pady=(0, 15))
        
        # Thumbnail
        self.thumbnail_label = tk.Label(content_frame, text="🎬", font=('Segoe UI', 48),
                                       bg='#f5f5f5', width=12, height=3,
                                       relief='solid', bd=1)
        self.thumbnail_label.pack(side=tk.LEFT, padx=(0, 15))
        
        # Frame para informações em duas colunas
        info_grid = tk.Frame(content_frame, bg='white')
        info_grid.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Coluna 1
        col1 = tk.Frame(info_grid, bg='white')
        col1.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        tk.Label(col1, text="TÍTULO:", font=('Segoe UI', 9, 'bold'), bg='white', 
                fg='#666666').pack(anchor=tk.W, pady=(0, 2))
        self.info_labels['titulo'] = tk.Label(col1, text="-", font=('Segoe UI', 11, 'bold'),
                                              bg='white', fg='#333333', wraplength=300,
                                              justify=tk.LEFT)
        self.info_labels['titulo'].pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(col1, text="📺 CANAL:", font=('Segoe UI', 9, 'bold'), bg='white',
                fg='#666666').pack(anchor=tk.W, pady=(0, 2))
        self.info_labels['canal'] = tk.Label(col1, text="-", font=('Segoe UI', 10),
                                             bg='white', fg='#333333')
        self.info_labels['canal'].pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(col1, text="⏱️ DURAÇÃO:", font=('Segoe UI', 9, 'bold'), bg='white',
                fg='#666666').pack(anchor=tk.W, pady=(0, 2))
        self.info_labels['duracao'] = tk.Label(col1, text="-", font=('Segoe UI', 10),
                                               bg='white', fg='#333333')
        self.info_labels['duracao'].pack(anchor=tk.W, pady=(0, 10))
        
        # Coluna 2
        col2 = tk.Frame(info_grid, bg='white')
        col2.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        tk.Label(col2, text="👁️ VISUALIZAÇÕES:", font=('Segoe UI', 9, 'bold'), bg='white',
                fg='#666666').pack(anchor=tk.W, pady=(0, 2))
        self.info_labels['visualizacoes'] = tk.Label(col2, text="-", font=('Segoe UI', 10),
                                                     bg='white', fg='#333333')
        self.info_labels['visualizacoes'].pack(anchor=tk.W, pady=(0, 10))
        
        tk.Label(col2, text="📅 PUBLICADO:", font=('Segoe UI', 9, 'bold'), bg='white',
                fg='#666666').pack(anchor=tk.W, pady=(0, 2))
        self.info_labels['data'] = tk.Label(col2, text="-", font=('Segoe UI', 10),
                                            bg='white', fg='#333333')
        self.info_labels['data'].pack(anchor=tk.W, pady=(0, 10))
        
        # Qualidades disponíveis (badges)
        self.qualities_frame = tk.Frame(info_card, bg='white')
        self.qualities_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        tk.Label(self.qualities_frame, text="🎯 QUALIDADES DISPONÍVEIS:", 
                font=('Segoe UI', 9, 'bold'), bg='white', fg='#666666').pack(anchor=tk.W)
        
        self.qualities_container = tk.Frame(self.qualities_frame, bg='white')
        self.qualities_container.pack(fill=tk.X, pady=(5, 0))
        
        # ===== CARD: PROGRESSO DO DOWNLOAD =====
        progress_card = tk.Frame(scrollable_frame, bg='white', relief='flat', bd=1,
                                highlightbackground='#e0e0e0', highlightthickness=1)
        progress_card.pack(fill=tk.X, padx=20, pady=10)
        
        # Título
        progress_title = tk.Label(progress_card, text="📥 PROGRESSO DO DOWNLOAD", 
                                 font=('Segoe UI', 11, 'bold'),
                                 bg='white', fg=self.accent_color)
        progress_title.pack(anchor=tk.W, padx=15, pady=(15, 10))
        
        # Barra de progresso
        progress_frame = tk.Frame(progress_card, bg='white')
        progress_frame.pack(fill=tk.X, padx=15, pady=(0, 10))
        
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(progress_frame, variable=self.progress_var,
                                            maximum=100, length=400,
                                            style='Accent.Horizontal.TProgressbar')
        self.progress_bar.pack(fill=tk.X, pady=5)
        
        # Configurar estilo da barra de progresso
        style = ttk.Style()
        style.configure('Accent.Horizontal.TProgressbar', 
                       background=self.accent_color,
                       troughcolor='#e0e0e0')
        
        # Indicador circular de porcentagem
        percent_frame = tk.Frame(progress_frame, bg='white')
        percent_frame.pack(pady=10)
        
        self.percent_canvas = tk.Canvas(percent_frame, width=60, height=60, bg='white', 
                                        highlightthickness=0)
        self.percent_canvas.pack(side=tk.LEFT, padx=(0, 20))
        
        # Desenhar círculo de progresso
        self.create_progress_circle(0)
        
        # Informações detalhadas
        details_frame = tk.Frame(percent_frame, bg='white')
        details_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        
        # Linha 1
        line1 = tk.Frame(details_frame, bg='white')
        line1.pack(fill=tk.X, pady=2)
        
        tk.Label(line1, text="📊 PROGRESSO:", font=('Segoe UI', 9, 'bold'),
                bg='white', fg='#666666').pack(side=tk.LEFT)
        self.progress_label = tk.Label(line1, text="0%", font=('Segoe UI', 10, 'bold'),
                                       bg='white', fg=self.accent_color)
        self.progress_label.pack(side=tk.LEFT, padx=(5, 20))
        
        tk.Label(line1, text="⚡ VELOCIDADE:", font=('Segoe UI', 9, 'bold'),
                bg='white', fg='#666666').pack(side=tk.LEFT)
        self.speed_label = tk.Label(line1, text="-- KB/s", font=('Segoe UI', 10),
                                    bg='white', fg='#333333')
        self.speed_label.pack(side=tk.LEFT, padx=5)
        
        # Linha 2
        line2 = tk.Frame(details_frame, bg='white')
        line2.pack(fill=tk.X, pady=2)
        
        tk.Label(line2, text="💾 TAMANHO:", font=('Segoe UI', 9, 'bold'),
                bg='white', fg='#666666').pack(side=tk.LEFT)
        self.size_label = tk.Label(line2, text="-- / --", font=('Segoe UI', 10),
                                   bg='white', fg='#333333')
        self.size_label.pack(side=tk.LEFT, padx=(5, 20))
        
        tk.Label(line2, text="⏱️ TEMPO RESTANTE:", font=('Segoe UI', 9, 'bold'),
                bg='white', fg='#666666').pack(side=tk.LEFT)
        self.eta_label = tk.Label(line2, text="--", font=('Segoe UI', 10),
                                  bg='white', fg='#333333')
        self.eta_label.pack(side=tk.LEFT, padx=5)
        
        # ===== CARD: AÇÕES DE DOWNLOAD =====
        actions_card = tk.Frame(scrollable_frame, bg='white', relief='flat', bd=1,
                               highlightbackground='#e0e0e0', highlightthickness=1)
        actions_card.pack(fill=tk.X, padx=20, pady=10)
        
        # Título
        actions_title = tk.Label(actions_card, text="⚡ AÇÕES", font=('Segoe UI', 11, 'bold'),
                                bg='white', fg=self.accent_color)
        actions_title.pack(anchor=tk.W, padx=15, pady=(15, 10))
        
        # Frame de botões
        buttons_frame = tk.Frame(actions_card, bg='white')
        buttons_frame.pack(fill=tk.X, padx=15, pady=(0, 15))
        
        button_style = {
            'font': ('Segoe UI', 10, 'bold'),
            'bd': 0,
            'padx': 20,
            'pady': 10,
            'cursor': 'hand2'
        }
        
        # Botão Vídeo
        self.video_btn = tk.Button(buttons_frame, text="🎬 BAIXAR VÍDEO (MP4)", 
                                   bg=self.accent_color, fg='white',
                                   command=lambda: self.start_download('video'),
                                   state='disabled', **button_style)
        self.video_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        # Botão Escolher Qualidade
        self.quality_btn = tk.Button(buttons_frame, text="🎨 ESCOLHER QUALIDADE",
                                     bg=self.success_color, fg='white',
                                     command=self.choose_video_quality,
                                     state='disabled', **button_style)
        self.quality_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        # Botão Áudio
        self.audio_btn = tk.Button(buttons_frame, text="🎵 BAIXAR ÁUDIO (MP3)",
                                   bg='#ff8c00', fg='white',
                                   command=lambda: self.start_download('audio'),
                                   state='disabled', **button_style)
        self.audio_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        # Botão Cancelar
        self.cancel_btn = tk.Button(buttons_frame, text="❌ CANCELAR",
                                    bg=self.error_color, fg='white',
                                    command=self.cancel_download,
                                    state='disabled', **button_style)
        self.cancel_btn.pack(side=tk.LEFT, padx=5, expand=True, fill=tk.X)
        
        # Adicionar efeitos hover
        self.add_button_hover_effects()
    
    def add_button_hover_effects(self):
        """Adiciona efeitos hover aos botões"""
        buttons = [
            (self.video_btn, self.accent_color, '#005a9e'),
            (self.quality_btn, self.success_color, '#1e7e34'),
            (self.audio_btn, '#ff8c00', '#e67e00'),
            (self.cancel_btn, self.error_color, '#b02a37')
        ]
        
        for btn, color, hover_color in buttons:
            if btn:
                def on_enter(e, btn=btn, hover=hover_color):
                    btn.config(bg=hover)
                
                def on_leave(e, btn=btn, color=color):
                    btn.config(bg=color)
                
                btn.bind('<Enter>', on_enter)
                btn.bind('<Leave>', on_leave)
    
    def create_progress_circle(self, percent):
        """Cria um círculo de progresso estilizado"""
        if not self.percent_canvas:
            return
        
        self.percent_canvas.delete("all")
        angle = (percent / 100) * 360
        
        # Círculo de fundo
        self.percent_canvas.create_oval(5, 5, 55, 55, outline='#e0e0e0', width=3)
        
        # Arco de progresso
        if percent > 0:
            self.percent_canvas.create_arc(5, 5, 55, 55, start=90, extent=-angle,
                                           outline=self.accent_color, width=3, style='arc')
        
        # Texto da porcentagem
        self.percent_canvas.create_text(30, 30, text=f"{int(percent)}%",
                                        font=('Segoe UI', 12, 'bold'), fill=self.accent_color)
    
    def clear_placeholder(self):
        """Limpa o placeholder do campo URL"""
        if self.url_entry.get() == "https://www.youtube.com/watch?v=...":
            self.url_entry.delete(0, tk.END)
    
    def set_placeholder(self):
        """Restaura o placeholder se o campo estiver vazio"""
        if not self.url_entry.get().strip():
            self.url_entry.delete(0, tk.END)
            self.url_entry.insert(0, "https://www.youtube.com/watch?v=...")
    
    def clear_url(self):
        """Limpa o campo URL e informações"""
        self.url_entry.delete(0, tk.END)
        self.set_placeholder()
        self.clear_video_info()
    
    def clear_video_info(self):
        """Limpa todas as informações do vídeo"""
        for key in self.info_labels:
            self.info_labels[key].config(text="-")
        
        # Limpar badges de qualidade
        if hasattr(self, 'qualities_container'):
            for widget in self.qualities_container.winfo_children():
                widget.destroy()
        
        # Resetar thumbnail
        if hasattr(self, 'thumbnail_label'):
            self.thumbnail_label.config(text="🎬", bg='#f5f5f5')
    
    def update_qualities_badges(self, formats):
        """Atualiza os badges de qualidades disponíveis"""
        if not hasattr(self, 'qualities_container'):
            return
        
        # Limpar badges existentes
        for widget in self.qualities_container.winfo_children():
            widget.destroy()
        
        # Criar badges para cada qualidade
        for fmt in formats[:8]:
            badge = tk.Frame(self.qualities_container, bg='#f0f0f0', relief='flat',
                            bd=1, highlightbackground='#e0e0e0', highlightthickness=1)
            badge.pack(side=tk.LEFT, padx=2, pady=2)
            
            text = fmt['resolution']
            if fmt.get('codec_display'):
                text += f" ({fmt['codec_display']})"
            
            label = tk.Label(badge, text=text, font=('Segoe UI', 8),
                            bg='#f0f0f0', fg='#666666', padx=8, pady=3)
            label.pack()
    
    def show_floating_message(self, message, tipo):
        """Mostra mensagem flutuante temporária"""
        msg_frame = tk.Frame(self.root, bg='#333333', relief='flat', bd=0)
        msg_frame.place(relx=0.5, rely=0.05, anchor='n')
        
        bg_color = self.success_color if tipo == 'success' else self.error_color
        
        label = tk.Label(msg_frame, text=message, font=('Segoe UI', 10, 'bold'),
                        bg=bg_color, fg='white', padx=20, pady=10)
        label.pack()
        
        def fade_out():
            msg_frame.place_forget()
        
        self.root.after(3000, fade_out)
    
    def get_video_info(self):
        """Versão atualizada com feedback visual melhorado"""
        url = self.url_entry.get().strip()
        if not url or url == "https://www.youtube.com/watch?v=...":
            self.show_floating_message("⚠️ Digite uma URL válida!", "error")
            return
        
        # Desabilitar botões durante consulta
        self.video_btn.config(state='disabled')
        self.quality_btn.config(state='disabled')
        self.audio_btn.config(state='disabled')
        
        # Mostrar indicador de carregamento
        self.info_labels['titulo'].config(text="🔄 Carregando informações...")
        
        def fetch_info():
            try:
                info = self.downloader.get_video_info(url)
                
                if info:
                    # Atualizar informações
                    self.root.after(0, lambda: self.info_labels['titulo'].config(
                        text=info.get('title', '-')))
                    
                    duration = info.get('duration', 0)
                    minutes = duration // 60
                    seconds = duration % 60
                    self.root.after(0, lambda: self.info_labels['duracao'].config(
                        text=f"{minutes}:{seconds:02d}"))
                    
                    self.root.after(0, lambda: self.info_labels['canal'].config(
                        text=info.get('uploader', '-')))
                    
                    views = info.get('view_count', 0)
                    self.root.after(0, lambda: self.info_labels['visualizacoes'].config(
                        text=f"{views:,}"))
                    
                    upload_date = info.get('upload_date', '')
                    if upload_date and len(upload_date) == 8:
                        data = f"{upload_date[6:8]}/{upload_date[4:6]}/{upload_date[0:4]}"
                        self.root.after(0, lambda: self.info_labels['data'].config(text=data))
                    
                    # Atualizar thumbnail
                    self.root.after(0, lambda: self.thumbnail_label.config(text="🎥"))
                    
                    # Carregar qualidades
                    self.root.after(100, lambda: self.load_qualidades(url))
                    
                    self.root.after(0, lambda: self.show_floating_message(
                        "✅ Informações obtidas com sucesso!", "success"))
                else:
                    self.root.after(0, lambda: self.clear_video_info())
                    self.root.after(0, lambda: self.show_floating_message(
                        "❌ Falha ao obter informações do vídeo", "error"))
                    
            except Exception as e:
                self.root.after(0, lambda: self.clear_video_info())
                self.root.after(0, lambda: self.show_floating_message(
                    f"❌ Erro: {str(e)[:50]}", "error"))
            finally:
                self.root.after(0, lambda: self.video_btn.config(state='normal'))
                self.root.after(0, lambda: self.quality_btn.config(state='normal'))
                self.root.after(0, lambda: self.audio_btn.config(state='normal'))
        
        threading.Thread(target=fetch_info, daemon=True).start()
    
    def load_qualidades(self, url):
        """Carrega as qualidades disponíveis e exibe como badges"""
        try:
            formats = self.downloader.get_video_formats(url)
            if formats:
                self.available_qualities = formats
                self.root.after(0, lambda: self.update_qualities_badges(formats))
                self.log(f"📊 {len(formats)} qualidades disponíveis", 'info')
        except Exception as e:
            self.log(f"⚠️ Erro ao carregar qualidades: {e}", 'warning')
    
    def start_download(self, tipo):
        """Inicia o download (vídeo ou áudio)"""
        url = self.url_entry.get().strip()
        if not url or url == "https://www.youtube.com/watch?v=...":
            messagebox.showwarning("Aviso", "Digite uma URL!")
            return
        
        # Desabilitar botões durante download
        self.video_btn.config(state='disabled')
        self.quality_btn.config(state='disabled')
        self.audio_btn.config(state='disabled')
        self.cancel_btn.config(state='normal')
        self.url_entry.config(state='disabled')
        
        # Reset progresso
        self.progress_var.set(0)
        self.progress_label.config(text="0%")
        self.speed_label.config(text="-- KB/s")
        self.size_label.config(text="-- / --")
        self.eta_label.config(text="--")
        self.create_progress_circle(0)
        
        def download():
            try:
                if tipo == 'video':
                    success = self.downloader.download_video(url, quality='best', video_format='mp4', silent=True)
                else:
                    success = self.downloader.download_audio(url, silent=True)
                
                self.root.after(0, self.download_complete, success)
            except Exception as e:
                self.root.after(0, self.download_complete, False, str(e))
        
        self.download_thread = threading.Thread(target=download, daemon=True)
        self.download_thread.start()
        
        # Iniciar monitoramento de progresso
        self.monitor_progress()
    
    def monitor_progress(self):
        """Monitora o progresso do download com atualização visual"""
        if self.download_thread and self.download_thread.is_alive():
            if self.progress_var.get() < 90:
                new_value = self.progress_var.get() + 1
                self.progress_var.set(new_value)
                self.progress_label.config(text=f"{int(new_value)}%")
                self.create_progress_circle(new_value)
            
            self.root.after(500, self.monitor_progress)
    
    def download_complete(self, success, error_msg=None):
        """Callback quando download termina com feedback visual"""
        self.video_btn.config(state='normal')
        self.quality_btn.config(state='normal')
        self.audio_btn.config(state='normal')
        self.cancel_btn.config(state='disabled')
        self.url_entry.config(state='normal')
        self.progress_var.set(100)
        self.progress_label.config(text="100%")
        self.create_progress_circle(100)
        
        if success:
            self.speed_label.config(text="Concluído!")
            self.size_label.config(text="Download finalizado")
            self.eta_label.config(text="0s")
            
            # Estilo de sucesso
            style = ttk.Style()
            style.configure('Success.Horizontal.TProgressbar', background=self.success_color)
            self.progress_bar.config(style='Success.Horizontal.TProgressbar')
            
            self.show_floating_message("✅ Download concluído com sucesso!", "success")
            self.log("✅ Download concluído com sucesso!", 'success')
        else:
            self.progress_label.config(text="Erro")
            self.create_progress_circle(0)
            msg = error_msg or "Erro desconhecido"
            self.show_floating_message(f"❌ Falha no download: {msg}", "error")
            self.log(f"❌ Erro no download: {msg}", 'error')
    
    def cancel_download(self):
        """Cancela o download atual"""
        self.cancel_btn.config(state='disabled')
        self.progress_label.config(text="Cancelado")
        self.speed_label.config(text="--")
        self.size_label.config(text="-- / --")
        self.eta_label.config(text="--")
        self.create_progress_circle(0)
        self.log("⏸️ Download cancelado pelo usuário", 'warning')
        self.show_floating_message("⏸️ Download cancelado", "warning")
    
    def choose_video_quality(self):
        """Abre diálogo para escolher qualidade do vídeo"""
        url = self.url_entry.get().strip()
        if not url or url == "https://www.youtube.com/watch?v=...":
            messagebox.showwarning("Aviso", "Digite uma URL primeiro!")
            return
        
        if self.available_qualities:
            self.show_quality_dialog(self.available_qualities, url)
        else:
            self.video_btn.config(state='disabled')
            self.quality_btn.config(state='disabled')
            self.audio_btn.config(state='disabled')
            
            def fetch_formats():
                try:
                    formats = self.downloader.get_video_formats(url)
                    
                    if formats:
                        self.root.after(0, lambda: self.show_quality_dialog(formats, url))
                    else:
                        self.root.after(0, lambda: messagebox.showwarning("Aviso", 
                            "Não foi possível obter as qualidades disponíveis!\n\nUsando melhor qualidade padrão."))
                        self.root.after(0, lambda: self.start_download('video'))
                    
                    self.root.after(0, lambda: self.video_btn.config(state='normal'))
                    self.root.after(0, lambda: self.quality_btn.config(state='normal'))
                    self.root.after(0, lambda: self.audio_btn.config(state='normal'))
                    
                except Exception as e:
                    self.root.after(0, lambda: messagebox.showerror("Erro", f"Erro ao obter qualidades:\n{str(e)}"))
                    self.root.after(0, lambda: self.video_btn.config(state='normal'))
                    self.root.after(0, lambda: self.quality_btn.config(state='normal'))
                    self.root.after(0, lambda: self.audio_btn.config(state='normal'))
            
            threading.Thread(target=fetch_formats, daemon=True).start()
    
    def show_quality_dialog(self, formats, url):
        """Mostra diálogo de escolha de qualidade"""
        dialog = QualidadeDialog(self, formats, url)
        self.root.wait_window(dialog.dialog)
        
        if dialog.selected_quality:
            self.log(f"📊 Qualidade selecionada: {dialog.selected_quality}", 'info')
            self.log(f"📦 Formato selecionado: {dialog.selected_format}", 'info')
            if dialog.selected_format_id:
                self.log(f"🆔 Format ID: {dialog.selected_format_id}", 'info')
            self.download_video_with_format(url, dialog.selected_quality, dialog.selected_format)
        else:
            self.log("⚠️ Nenhuma qualidade selecionada", 'warning')
    
    def download_video_with_format(self, url, quality, video_format):
        """Inicia download de vídeo com qualidade e formato específicos"""
        self.video_btn.config(state='disabled')
        self.quality_btn.config(state='disabled')
        self.audio_btn.config(state='disabled')
        self.cancel_btn.config(state='normal')
        self.url_entry.config(state='disabled')
        
        self.progress_var.set(0)
        self.progress_label.config(text="0%")
        self.speed_label.config(text="-- KB/s")
        self.size_label.config(text="-- / --")
        self.eta_label.config(text="--")
        self.create_progress_circle(0)
        
        if quality == 'best':
            quality_msg = f"melhor qualidade disponível em {video_format.upper()}"
        else:
            quality_msg = f"qualidade {quality} em {video_format.upper()}"
        
        self.log(f"📥 Iniciando download com {quality_msg}", 'info')
        self.show_floating_message(f"📥 Baixando com {quality_msg}", "info")
        
        def download():
            try:
                success = self.downloader.download_video(url, quality=quality, video_format=video_format, silent=True)
                self.root.after(0, self.download_complete, success)
            except Exception as e:
                self.root.after(0, self.download_complete, False, str(e))
        
        self.download_thread = threading.Thread(target=download, daemon=True)
        self.download_thread.start()
        self.monitor_progress()
    
    def update_ffmpeg_status(self):
        """Atualiza o status do FFmpeg"""
        if self.downloader.check_ffmpeg():
            self.ffmpeg_status.config(text="✅ FFmpeg OK", fg=self.success_color)
        else:
            self.ffmpeg_status.config(text="❌ FFmpeg não encontrado", fg=self.error_color)
    
    def paste_url(self):
        """Cola URL da área de transferência"""
        try:
            import pyperclip
            url = pyperclip.paste()
            self.url_entry.delete(0, tk.END)
            self.url_entry.insert(0, url)
            self.clear_placeholder()
        except:
            try:
                self.url_entry.event_generate('<<Paste>>')
            except:
                messagebox.showwarning("Aviso", "Não foi possível colar automaticamente. Use Ctrl+V")
    
    # ===== MÉTODOS DE PLAYLIST (resumidos para manter o código funcional) =====
    def detect_playlist(self):
        """Detecta se a URL é de uma playlist"""
        url = self.url_entry.get().strip()
        if not url:
            return False
        
        if self.downloader.is_playlist(url):
            self.log("📋 URL detectada como PLAYLIST", 'info')
            return True
        return False
    
    # ===== MÉTODOS DE LISTA (mantidos da versão original) =====
    def create_list_download_tab(self):
        """Cria a aba de lista de downloads (simplificada)"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(tab, text="📋 Lista de Downloads")
        
        tk.Label(tab, text="Funcionalidade de lista de downloads", 
                font=('Segoe UI', 12), bg=self.bg_color).pack(pady=50)
    
    def create_converter_tab(self):
        """Cria a aba de conversor (simplificada)"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(tab, text="🔄 Conversor de Áudio")
        
        tk.Label(tab, text="Funcionalidade de conversor de áudio", 
                font=('Segoe UI', 12), bg=self.bg_color).pack(pady=50)
    
    def create_settings_tab(self):
        """Cria a aba de configurações (simplificada)"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(tab, text="⚙️ Configurações")
        
        # Frame de local de download
        location_frame = tk.LabelFrame(tab, text="Local de Download", 
                                       font=('Segoe UI', 10, 'bold'),
                                       bg='white', fg=self.accent_color, padx=10, pady=10)
        location_frame.pack(fill=tk.X, padx=20, pady=20)
        
        current_frame = tk.Frame(location_frame, bg='white')
        current_frame.pack(fill=tk.X, pady=5)
        
        tk.Label(current_frame, text="Pasta atual:", font=('Segoe UI', 9, 'bold'),
                bg='white').pack(side=tk.LEFT)
        self.current_path_label = tk.Label(current_frame, 
                                          text=str(self.downloader.download_base),
                                          bg='white', font=('Segoe UI', 9))
        self.current_path_label.pack(side=tk.LEFT, padx=5)
        
        buttons_frame = tk.Frame(location_frame, bg='white')
        buttons_frame.pack(fill=tk.X, pady=10)
        
        tk.Button(buttons_frame, text="📁 Escolher Pasta", 
                 command=self.choose_folder, bg=self.accent_color, fg='white',
                 font=('Segoe UI', 9), padx=15, pady=5, cursor='hand2', bd=0).pack(side=tk.LEFT, padx=5)
    
    def create_status_tab(self):
        """Cria a aba de status com log"""
        tab = tk.Frame(self.notebook, bg=self.bg_color)
        self.notebook.add(tab, text="📊 Status")
        
        # Frame de log
        log_frame = tk.LabelFrame(tab, text="Log de Atividades", 
                                  font=('Segoe UI', 10, 'bold'),
                                  bg='white', fg=self.accent_color, padx=10, pady=10)
        log_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # Text widget para log
        self.log_text = tk.Text(log_frame, height=15, wrap=tk.WORD, 
                               font=('Consolas', 9), bg='#f8f9fa')
        scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=scrollbar.set)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Configurar tags
        self.log_text.tag_config('success', foreground=self.success_color)
        self.log_text.tag_config('error', foreground=self.error_color)
        self.log_text.tag_config('warning', foreground='#ff8c00')
        self.log_text.tag_config('info', foreground=self.accent_color)
        
        # Botão limpar log
        tk.Button(tab, text="🧹 Limpar Log", 
                 command=self.clear_log, bg='#6c757d', fg='white',
                 font=('Segoe UI', 9), padx=15, pady=5, cursor='hand2', bd=0).pack(pady=10)
    
    def create_status_bar(self, parent):
        """Cria a barra de status inferior"""
        status_frame = tk.Frame(parent, bg='#e9ecef', height=30)
        status_frame.pack(fill=tk.X, pady=(10, 0))
        status_frame.pack_propagate(False)
        
        self.folder_status = tk.Label(status_frame, 
                                      text=f"📁 {self.downloader.download_base}",
                                      bg='#e9ecef', font=('Segoe UI', 8))
        self.folder_status.pack(side=tk.LEFT, padx=10, pady=5)
    
    def choose_folder(self):
        """Abre diálogo para escolher pasta"""
        pasta = filedialog.askdirectory(
            title="Escolher pasta de download",
            initialdir=self.downloader.download_base
        )
        
        if pasta:
            self.downloader.download_base = Path(pasta)
            self.downloader.update_paths()
            self.current_path_label.config(text=str(self.downloader.download_base))
            self.folder_status.config(text=f"📁 {self.downloader.download_base}")
            self.log(f"📂 Pasta alterada para: {pasta}", 'info')
            self.show_floating_message(f"📂 Pasta alterada: {pasta}", "success")
    
    def log(self, message, tag='info'):
        """Adiciona mensagem ao log"""
        if not hasattr(self, 'log_text') or not self.log_text:
            return
        
        timestamp = datetime.now().strftime('%H:%M:%S')
        self.log_text.insert(tk.END, f"[{timestamp}] ", 'info')
        self.log_text.insert(tk.END, f"{message}\n", tag)
        self.log_text.see(tk.END)
    
    def clear_log(self):
        """Limpa o log"""
        if hasattr(self, 'log_text') and self.log_text:
            self.log_text.delete(1.0, tk.END)
    
    def on_closing(self):
        """Callback ao fechar a janela"""
        if messagebox.askokcancel("Sair", "Deseja realmente sair?"):
            self.root.destroy()


def main():
    """Função principal para iniciar a interface gráfica"""
    root = tk.Tk()
    app = YouTubeDownloaderGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()