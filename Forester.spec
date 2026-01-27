# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller spec file for Forester application.
"""

import sys
sys.setrecursionlimit(10000)
import platform
from PyInstaller.utils.hooks import collect_submodules, collect_data_files
from PyInstaller.building.build_main import Analysis, PYZ, EXE

if platform.system() == "Darwin":
    icon_path = 'app/resources/app_logo.icns'
else:
    icon_path = 'app/resources/app_logo.ico'

block_cipher = None

# Collect hidden imports
hidden_imports = collect_submodules('rasterio') \
                 + collect_submodules('reportlab') \
                 + collect_submodules('PySide6') \
                 + collect_submodules('scipy') \
                 + ['numpy', 'pandas', 'sklearn.decomposition', 'matplotlib', 'matplotlib.pyplot', 'torchvision', 'torch']

# Collect data files
datas = [
    ('app/modules/model/model.pt', 'app/modules/model'),
    ('app/modules/import_preprocess/pca_preprocessing_state.pkl', 'app/modules/import_preprocess'),
    ('app/resources', 'app/resources'),
]

a = Analysis(
    ['app/core/main.py'],
    pathex=['.'],
    binaries=[],
    datas=datas,
    hiddenimports=hidden_imports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludedimports=[],
    win_no_prefer_redirects=False,
    win_private_assemblies=False,
    cipher=block_cipher,
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    a.binaries,
    a.zipfiles,
    a.datas,
    [],
    name='Forester',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=False,
    disable_windowed_traceback=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
    icon=icon_path,
    onefile=True
)
if platform.system() == "Darwin":
    app = BUNDLE(
        exe,
        name="Forester.app",
        #icon=icon_path,
        bundle_identifier="com.mateuszdeptuch.forester",
    )
