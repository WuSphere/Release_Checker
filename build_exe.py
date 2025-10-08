#!/usr/bin/env python#!/usr/bin/env python3

"""# -*- coding: utf-8 -*-

Release Checker 打包脚本"""

使用 PyInstaller 创建独立的 exe 文件リリースチェッカー EXE 打包脚本

"""PyInstallerを使用してGUIアプリケーションを実行可能ファイルに変換

"""

import os

import sysimport os

import subprocessimport sys

import shutilimport subprocess

from pathlib import Pathimport shutil



def install_pyinstaller():def check_pyinstaller():

    """安装 PyInstaller"""    """PyInstallerがインストールされているかチェック"""

    print("PyInstaller をインストール中...")    try:

    try:        import PyInstaller

        subprocess.run([sys.executable, "-m", "pip", "install", "pyinstaller"], check=True)        print("✓ PyInstaller が見つかりました")

        print("✅ PyInstaller インストール完了")        return True

        return True    except ImportError:

    except subprocess.CalledProcessError as e:        print("✗ PyInstaller が見つかりません")

        print(f"❌ PyInstaller インストール失敗: {e}")        print("インストール中...")

        return False        try:

            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

def create_spec_file():            print("✓ PyInstaller のインストールが完了しました")

    """创建 .spec 文件"""            return True

    spec_content = '''# -*- mode: python ; coding: utf-8 -*-        except subprocess.CalledProcessError as e:

            print(f"✗ PyInstaller のインストールに失敗しました: {e}")

block_cipher = None            return False



a = Analysis(def create_spec_file():

    ['release_check_gui.py'],    """PyInstaller用の.specファイルを作成"""

    pathex=[],    spec_content = '''# -*- mode: python ; coding: utf-8 -*-

    binaries=[],

    datas=[block_cipher = None

        ('config.json', '.'),

        ('README.md', '.'),a = Analysis(

    ],    ['release_check_gui.py'],

    hiddenimports=[],    pathex=[],

    hookspath=[],    binaries=[],

    hooksconfig={},    datas=[

    runtime_hooks=[],        ('config.json', '.'),

    excludes=[],        ('release_check.py', '.'),

    win_no_prefer_redirects=False,    ],

    win_private_assemblies=False,    hiddenimports=[],

    cipher=block_cipher,    hooksconfig={},

    noarchive=False,    runtime_hooks=[],

)    excludes=[],

    win_no_prefer_redirects=False,

pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)    win_private_assemblies=False,

    cipher=block_cipher,

exe = EXE(    noarchive=False,

    pyz,)

    a.scripts,

    a.binaries,pyz = PYZ(a.pure, a.zipped_data, cipher=block_cipher)

    a.zipfiles,

    a.datas,exe = EXE(

    [],    pyz,

    name='ReleaseChecker',    a.scripts,

    debug=False,    a.binaries,

    bootloader_ignore_signals=False,    a.zipfiles,

    strip=False,    a.datas,

    upx=True,    [],

    upx_exclude=[],    name='リリースチェッカー',

    runtime_tmpdir=None,    debug=False,

    console=False,  # GUI アプリケーションなので False    bootloader_ignore_signals=False,

    disable_windowed_traceback=False,    strip=False,

    argv_emulation=False,    upx=True,

    target_arch=None,    upx_exclude=[],

    codesign_identity=None,    runtime_tmpdir=None,

    entitlements_file=None,    console=False,

    icon=None,  # アイコンファイルがあれば指定    disable_windowed_traceback=False,

    version_file=None,    argv_emulation=False,

)    target_arch=None,

'''    codesign_identity=None,

        entitlements_file=None,

    with open('ReleaseChecker.spec', 'w', encoding='utf-8') as f:    icon=None,

        f.write(spec_content))

    '''

    print("✅ .spec ファイルを作成しました")    

    with open('release_check_gui.spec', 'w', encoding='utf-8') as f:

def create_version_info():        f.write(spec_content)

    """创建版本信息文件"""    print("✓ .specファイルを作成しました")

    version_info = '''# UTF-8

#def build_exe():

# For more details about fixed file info 'ffi' see:    """EXEファイルを構築"""

# http://msdn.microsoft.com/en-us/library/ms646997.aspx    print("\nEXEファイルの構築を開始します...")

VSVersionInfo(    print("これには数分かかる場合があります...")

  ffi=FixedFileInfo(    

    filevers=(1,0,0,0),    try:

    prodvers=(1,0,0,0),        # PyInstallerを実行

    mask=0x3f,        cmd = [sys.executable, "-m", "PyInstaller", "--clean", "release_check_gui.spec"]

    flags=0x0,        result = subprocess.run(cmd, capture_output=True, text=True, encoding='utf-8')

    OS=0x40004,        

    fileType=0x1,        if result.returncode == 0:

    subtype=0x0,            print("✓ EXEファイルの構築が完了しました")

    date=(0, 0)            

    ),            # 構築されたファイルの場所を確認

  kids=[            exe_path = os.path.join('dist', 'リリースチェッカー.exe')

    StringFileInfo(            if os.path.exists(exe_path):

      [                print(f"✓ EXEファイルが作成されました: {exe_path}")

      StringTable(                print(f"   ファイルサイズ: {os.path.getsize(exe_path) / (1024*1024):.1f} MB")

        u'041104B0',                return True

        [StringStruct(u'CompanyName', u'Release Checker'),            else:

        StringStruct(u'FileDescription', u'Release Checker - ファイルエンコーディング検査ツール'),                print("✗ EXEファイルが見つかりません")

        StringStruct(u'FileVersion', u'1.0.0.0'),                return False

        StringStruct(u'InternalName', u'ReleaseChecker'),        else:

        StringStruct(u'LegalCopyright', u'Copyright 2025'),            print("✗ EXE構築に失敗しました")

        StringStruct(u'OriginalFilename', u'ReleaseChecker.exe'),            print("エラー出力:")

        StringStruct(u'ProductName', u'Release Checker'),            print(result.stderr)

        StringStruct(u'ProductVersion', u'1.0.0.0')])            return False

      ]),             

    VarFileInfo([VarStruct(u'Translation', [1041, 1200])])    except Exception as e:

  ]        print(f"✗ 構築中にエラーが発生しました: {e}")

)        return False

'''

    def create_portable_package():

    with open('version_info.txt', 'w', encoding='utf-8') as f:    """ポータブルパッケージを作成"""

        f.write(version_info)    print("\nポータブルパッケージを作成中...")

        

    print("✅ バージョン情報ファイルを作成しました")    package_dir = "リリースチェッカー_ポータブル"

    

def build_exe():    # パッケージディレクトリを作成

    """构建 exe 文件"""    if os.path.exists(package_dir):

    print("EXE ファイルをビルド中...")        shutil.rmtree(package_dir)

        os.makedirs(package_dir)

    try:    

        # 使用 spec 文件构建    # EXEファイルをコピー

        result = subprocess.run([    exe_src = os.path.join('dist', 'リリースチェッカー.exe')

            sys.executable, "-m", "PyInstaller",     exe_dst = os.path.join(package_dir, 'リリースチェッカー.exe')

            "--clean",    shutil.copy2(exe_src, exe_dst)

            "--onefile",    

            "--windowed",    # 設定ファイルをコピー

            "--name", "ReleaseChecker",    if os.path.exists('config.json'):

            "--add-data", "config.json;.",        shutil.copy2('config.json', os.path.join(package_dir, 'config.json'))

            "--add-data", "README.md;.",    

            "--distpath", "dist",    # READMEをコピー

            "--workpath", "build_temp",    if os.path.exists('README.md'):

            "--specpath", ".",        shutil.copy2('README.md', os.path.join(package_dir, 'README.md'))

            "release_check_gui.py"    

        ], check=True, capture_output=True, text=True)    # 使用方法ファイルを作成

            usage_content = '''リリースチェッカー 使用方法

        print("✅ EXE ファイルのビルドが完了しました")==========================================

        return True

        このフォルダ内のファイル:

    except subprocess.CalledProcessError as e:- リリースチェッカー.exe : メインアプリケーション

        print(f"❌ ビルド失敗: {e}")- config.json : 設定ファイル（初期値）

        print(f"エラー出力: {e.stderr}")- README.md : 詳細な使用方法

        return False

使用方法:

def create_portable_package():1. リリースチェッカー.exe をダブルクリックして起動

    """创建便携版打包"""2. 設定を確認・変更

    print("ポータブル版パッケージを作成中...")3. 「スキャン実行」ボタンをクリック

    4. 結果のCSVファイルが生成されます

    package_dir = "ReleaseChecker_Portable"

    注意:

    # 创建打包目录- このアプリケーションはポータブル版です

    if os.path.exists(package_dir):- インストールは不要で、どこに配置しても動作します

        shutil.rmtree(package_dir)- 実行時に一時ファイルが作成されますが、終了時に自動削除されます

    os.makedirs(package_dir)'''

        

    # 复制必要文件    with open(os.path.join(package_dir, '使用方法.txt'), 'w', encoding='utf-8') as f:

    files_to_copy = [        f.write(usage_content)

        "dist/ReleaseChecker.exe",    

        "config.json",    print(f"✓ ポータブルパッケージを作成しました: {package_dir}")

        "README.md"    print(f"   このフォルダ全体を配布できます")

    ]

    def cleanup():

    for file_path in files_to_copy:    """一時ファイルを清理"""

        if os.path.exists(file_path):    print("\n一時ファイルを清理中...")

            if file_path.startswith("dist/"):    

                dest_name = os.path.basename(file_path)    # build フォルダを削除

            else:    if os.path.exists('build'):

                dest_name = file_path        shutil.rmtree('build')

                    print("✓ buildフォルダを削除しました")

            shutil.copy2(file_path, os.path.join(package_dir, dest_name))    

            print(f"  📄 {file_path} をコピーしました")    # .specファイルを削除

        else:    if os.path.exists('release_check_gui.spec'):

            print(f"  ⚠️  {file_path} が見つかりません")        os.remove('release_check_gui.spec')

            print("✓ .specファイルを削除しました")

    # 创建使用说明

    usage_text = """# Release Checker - 使用方法def main():

    print("リリースチェッカー EXE構築ツール")

## 実行方法    print("=" * 60)

1. ReleaseChecker.exe をダブルクリックして起動    

2. GUIで設定を行い、スキャンを実行    # 現在のディレクトリを確認

    print(f"現在のディレクトリ: {os.getcwd()}")

## ファイル説明    

- ReleaseChecker.exe: メインアプリケーション    # 必要なファイルが存在するかチェック

- config.json: 設定ファイル    required_files = ['release_check_gui.py', 'release_check.py']

- README.md: 詳細説明    for file in required_files:

        if not os.path.exists(file):

## システム要件            print(f"✗ 必要なファイルが見つかりません: {file}")

- Windows 10/11            input("何かキーを押して終了...")

- .NET Framework (通常は既にインストール済み)            sys.exit(1)

        else:

## 注意事項            print(f"✓ {file} が見つかりました")

- 初回実行時にWindowsの警告が表示される場合がありますが、    

  「詳細情報」→「実行」で起動できます    # PyInstallerのチェック・インストール

- セキュリティソフトによってはブロックされる場合があります    if not check_pyinstaller():

"""        print("PyInstallerのセットアップに失敗しました")

            input("何かキーを押して終了...")

    with open(os.path.join(package_dir, "使用方法.txt"), 'w', encoding='utf-8') as f:        sys.exit(1)

        f.write(usage_text)    

        # .specファイルを作成

    print(f"✅ ポータブル版パッケージを作成しました: {package_dir}/")    create_spec_file()

    return package_dir    

    # EXEファイルを構築

def cleanup_build_files():    if build_exe():

    """清理构建文件"""        # ポータブルパッケージを作成

    print("ビルドファイルをクリーンアップ中...")        create_portable_package()

            

    cleanup_items = [        # 一時ファイルを清理

        "build_temp",        cleanup()

        "__pycache__",        

        "ReleaseChecker.spec",        print("\n" + "=" * 60)

        "version_info.txt"        print("✓ EXE化が完了しました！")

    ]        print("\n配布用ファイル:")

            print("- リリースチェッカー_ポータブル/ (フォルダ全体)")

    for item in cleanup_items:        print("- または dist/リリースチェッカー.exe (単体)")

        if os.path.exists(item):        print("\nポータブルフォルダ全体を配布することを推奨します。")

            if os.path.isdir(item):    else:

                shutil.rmtree(item)        print("\nEXE構築に失敗しました")

            else:    

                os.remove(item)    input("\n何かキーを押して終了...")

            print(f"  🗑️  {item} を削除しました")

if __name__ == "__main__":

def main():    main()
    """主函数"""
    print("=" * 60)
    print("Release Checker EXE パッケージビルダー")
    print("=" * 60)
    
    # 检查必要文件
    required_files = ["release_check_gui.py", "release_check.py", "config.json"]
    missing_files = [f for f in required_files if not os.path.exists(f)]
    
    if missing_files:
        print(f"❌ 必要なファイルが見つかりません: {missing_files}")
        return False
    
    # 步骤1: 安装 PyInstaller
    if not install_pyinstaller():
        return False
    
    # 步骤2: 创建版本信息
    create_version_info()
    
    # 步骤3: 构建 EXE
    if not build_exe():
        return False
    
    # 步骤4: 创建便携版打包
    package_dir = create_portable_package()
    
    # 步骤5: 清理构建文件
    cleanup_build_files()
    
    print("\n" + "=" * 60)
    print("✅ ビルド完了!")
    print(f"📦 実行ファイル: dist/ReleaseChecker.exe")
    print(f"📁 ポータブル版: {package_dir}/")
    print("=" * 60)
    
    # 显示文件信息
    exe_path = "dist/ReleaseChecker.exe"
    if os.path.exists(exe_path):
        file_size = os.path.getsize(exe_path) / (1024 * 1024)  # MB
        print(f"📊 EXE ファイルサイズ: {file_size:.2f} MB")
    
    return True

if __name__ == "__main__":
    main()