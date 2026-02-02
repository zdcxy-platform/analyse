# -*- mode: python ; coding: utf-8 -*-


block_cipher = None


a = Analysis(
    ['data_analyse.py'],
    pathex=[],
    binaries=[],
    datas=[('templates', 'templates'), ('static', 'static')],
    hiddenimports=['dmPython','sqlalchemy','shutil','multiprocessing','gunicorn','gunicorn.app','gunicorn.app.base','gunicorn.glogging','gunicorn.workers.ggevent','argparse','apscheduler','jwt','flask','engineio','flask_httpauth','blinker','click','itsdangerous','MarkupSafe','psutil','pydantic','setuptools','typing_extensions','influxdb_client','requests','ana','analyse.analyse_manager','analyse.perf_analyse','analyse.process_analyse','analyse.read_db','analyse.read_influxdb2','flask_siwadoc_jm.config','flask_siwadoc_jm.error','flask_siwadoc_jm.models','flask_siwadoc_jm.openapi','flask_siwadoc_jm.schema','flask_siwadoc_jm.utils','task.input','task.logmanage','task.task_manager_db','task.task_manager','data_analyse'],
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[],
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
    name='data_analyse',
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    upx_exclude=[],
    runtime_tmpdir=None,
    console=True,
    disable_windowed_traceback=False,
    argv_emulation=False,
    target_arch=None,
    codesign_identity=None,
    entitlements_file=None,
)
