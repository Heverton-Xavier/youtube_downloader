# hook-tkinter-completo.py
from PyInstaller.utils.hooks import collect_submodules, collect_data_files

# Forçar inclusão de todos os submódulos do tkinter
hiddenimports = [
    'tkinter',
    'tkinter.ttk',
    'tkinter.messagebox',
    'tkinter.filedialog',
    'tkinter.commondialog',
    'tkinter.constants',
    'tkinter.dialog',
    'tkinter.font',
    'tkinter.scrolledtext',
    'tkinter.simpledialog',
    'tkinter.colorchooser',
]

# Incluir arquivos de dados
datas = collect_data_files('tkinter')