# -*- mode: python ; coding: utf-8 -*-

block_cipher = None

app_name = 'MediaForge'
entry_script = 'mediaforge.py'

a = Analysis(
    [entry_script],
    pathex=[],
    binaries=[],
    datas=[
        ('assets/bin/ffmpeg', 'bin'),
        ('assets/bin/ffprobe', 'bin'),
        ('assets/licenses', 'licenses')
    ],
    hiddenimports=[
        'tkinter', 'tkinter.ttk', 'tkinter.filedialog', 'tkinter.messagebox', 'tkinter.scrolledtext',
    ],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
    noarchive=False,
)

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name=app_name,
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=False,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name=app_name,
)

app = BUNDLE(
    coll,
    name=f'{app_name}.app',
    icon='icon.icns',
    bundle_identifier='com.mediaforge.app',
    info_plist={
        'CFBundleDisplayName': 'MediaForge',
        'CFBundleIdentifier': 'com.mediaforge.app',
        'CFBundleVersion': '2.0.0',
        'CFBundleShortVersionString': '2.0.0',
        'NSHighResolutionCapable': True,
        'LSMinimumSystemVersion': '12.0',
    },
)


