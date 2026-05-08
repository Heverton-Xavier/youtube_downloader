# hook-tkinter.py
"""
Hook para garantir que o Tkinter seja incluído no executável
"""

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
]

# Incluir arquivos de dados do tkinter
datas = collect_data_files('tkinter')