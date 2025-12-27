#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
ZIPPEST - フォルダ内のファイルを個別の暗号化ZIPファイルに変換するツール
CLI版とGUI版の両方に対応
"""

import sys
import os
import argparse
import subprocess
import secrets
import string
from pathlib import Path
from datetime import datetime
import json
import csv

# GUI用（tkinterは標準ライブラリだが、CLIのみの場合はインポートエラーを避けるため）
try:
    import tkinter as tk
    from tkinter import ttk, filedialog, messagebox, scrolledtext
    GUI_AVAILABLE = True
except ImportError:
    GUI_AVAILABLE = False


class ZipEncryptor:
    """7z暗号化処理クラス（ファイル名暗号化対応）"""
    
    def __init__(self, password_length=32, sevenzip_path=None, verbose=False):
        self.password_length = password_length
        self.sevenzip_path = sevenzip_path or self._find_7zip()
        self.verbose = verbose
        self.password_list = []
        
    def _find_7zip(self):
        """7zipのパスを自動検出"""
        possible_paths = [
            '7z',
            '7za',
            '7z.exe',
            r'C:\Program Files\7-Zip\7z.exe',
            r'C:\Program Files (x86)\7-Zip\7z.exe',
            '/usr/local/bin/7z',
            '/usr/bin/7z',
        ]
        
        for path in possible_paths:
            try:
                result = subprocess.run([path], capture_output=True, timeout=5)
                if result.returncode == 0 or result.returncode == 7:  # 7zipはエラーコード7でも正常
                    return path
            except (FileNotFoundError, subprocess.TimeoutExpired):
                continue
        
        return None
    
    def _generate_password(self):
        """安全なランダムパスワードを生成"""
        # 7zipコマンドラインで問題となる文字を除外
        # ダブルクォート、バックスラッシュ、スペースなどは除外
        # セキュリティを保つため、多くの文字種を使用
        safe_punctuation = '!#$%&()*+,-./:;<=>?@[]^_`{|}~'
        alphabet = string.ascii_letters + string.digits + safe_punctuation
        password = ''.join(secrets.choice(alphabet) for _ in range(self.password_length))
        return password
    
    def _log(self, message):
        """ログ出力"""
        if self.verbose:
            print(message)
    
    def encrypt_file(self, file_path, output_path):
        """1つのファイルを暗号化ZIPに変換"""
        file_path = Path(file_path)
        output_path = Path(output_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"ファイルが見つかりません: {file_path}")
        
        # パスワード生成
        password = self._generate_password()
        
        # 7zipコマンドの構築
        # -p: パスワード指定（パスワードを別の引数として渡す）
        # -mhe=on: ファイル名も暗号化（ヘッダー暗号化）
        # -y: すべての質問にYes
        # 7z形式を使用（ファイル名暗号化に対応）
        zip_path = output_path / f"{file_path.name}.7z"
        
        # 絶対パスに変換（Windowsでパスの問題を回避）
        zip_path_abs = zip_path.resolve()
        file_path_abs = file_path.resolve()
        
        # 既存の7zファイルを削除（存在する場合）
        if zip_path_abs.exists():
            try:
                zip_path_abs.unlink()
                if self.verbose:
                    self._log(f"[DEBUG] 既存の7zファイルを削除: {zip_path_abs}")
            except Exception as e:
                if self.verbose:
                    self._log(f"[DEBUG] ZIPファイル削除エラー（無視）: {e}")
        
        # 7zipコマンドの構築
        # 注意: 7zipの正しい引数順序は "7z a <archive> <files> [options]"
        # オプションはファイル名の後に指定する必要がある（特にWindowsで重要）
        # 作業ディレクトリをファイルの親ディレクトリに設定
        # これにより、ファイル名を相対パスで指定できる
        cwd = str(file_path_abs.parent)
        
        # ZIPファイルのパスを作業ディレクトリからの相対パスに変換
        try:
            zip_path_relative = os.path.relpath(zip_path_abs, cwd)
        except ValueError:
            # 異なるドライブの場合は絶対パスを使用
            zip_path_relative = str(zip_path_abs)
        
        cmd = [
            str(self.sevenzip_path),
            'a',  # アーカイブ作成
            zip_path_relative,  # アーカイブファイル名（相対パスまたは絶対パス）
            file_path_abs.name,  # 圧縮するファイル（ファイル名のみ、作業ディレクトリが親ディレクトリのため）
            f'-p{password}',  # パスワードオプション
            '-mhe=on',  # ファイル名暗号化
            '-y'  # すべてYes
        ]
        
        # デバッグログ（パスワードは表示しない）
        if self.verbose:
            cmd_debug = cmd.copy()
            # パスワード部分をマスク
            for i, arg in enumerate(cmd_debug):
                if arg.startswith('-p'):
                    cmd_debug[i] = '-p***'
            self._log(f"[DEBUG] 実行コマンド: {' '.join(cmd_debug)}")
            self._log(f"[DEBUG] 7zファイルパス: {zip_path_abs}")
            self._log(f"[DEBUG] ファイルパス: {file_path_abs}")
            self._log(f"[DEBUG] 作業ディレクトリ: {cwd}")
            self._log(f"[DEBUG] 7zipパス: {self.sevenzip_path}")
        
        try:
            # 7zipを実行
            # Windowsではcp932（Shift-JIS）を使用（7zipの出力がcp932のため）
            # macOS/Linuxではutf-8を使用
            encoding = 'cp932' if sys.platform == 'win32' else 'utf-8'
            
            # Windowsでコマンドプロンプトウィンドウを表示しない
            creation_flags = 0
            if sys.platform == 'win32':
                creation_flags = subprocess.CREATE_NO_WINDOW
            
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,  # 5分のタイムアウト
                encoding=encoding,
                errors='replace',
                cwd=cwd,
                creationflags=creation_flags if sys.platform == 'win32' else 0
            )
            
            # デバッグ情報（常にエラー時は表示）
            if result.returncode != 0:
                self._log(f"[DEBUG] リターンコード: {result.returncode}")
                self._log(f"[DEBUG] 標準出力: {result.stdout}")
                self._log(f"[DEBUG] 標準エラー: {result.stderr}")
                error_msg = result.stderr.strip() if result.stderr.strip() else result.stdout.strip()
                if not error_msg:
                    error_msg = f"不明なエラー（リターンコード: {result.returncode}）"
                raise RuntimeError(f"7zipエラー: {error_msg}")
            
            # パスワード情報を記録
            self.password_list.append({
                'original': file_path.name,
                'zip': zip_path.name,
                'password': password,
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'original_path': str(file_path),
                'zip_path': str(zip_path)
            })
            
            self._log(f"✓ {file_path.name} → {zip_path.name}")
            return True
            
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"タイムアウト: {file_path.name}の処理が長すぎます")
        except Exception as e:
            raise RuntimeError(f"エラー: {file_path.name} - {str(e)}")
    
    def encrypt_folder(self, input_folder, output_folder=None, create_subfolder=False):
        """フォルダ内の全ファイルを暗号化7zに変換"""
        input_path = Path(input_folder)
        
        if create_subfolder:
            # 新規フォルダを作成する場合
            if output_folder:
                base_path = Path(output_folder)
            else:
                base_path = input_path.parent
            # 新規フォルダ名を生成（入力フォルダ名_encrypted）
            output_path = base_path / f"{input_path.name}_encrypted"
        else:
            # 既存フォルダに直接保存する場合
            if output_folder:
                output_path = Path(output_folder)
            else:
                # 出力フォルダが指定されていない場合は入力フォルダと同じ場所
                output_path = input_path.parent
        
        if not input_path.exists():
            raise FileNotFoundError(f"フォルダが見つかりません: {input_path}")
        
        if not input_path.is_dir():
            raise ValueError(f"フォルダではありません: {input_path}")
        
        # 出力フォルダを作成
        output_path.mkdir(parents=True, exist_ok=True)
        
        # ファイル一覧を取得（ディレクトリは除外）
        files = [f for f in input_path.iterdir() if f.is_file()]
        
        if not files:
            raise ValueError(f"処理するファイルが見つかりません: {input_path}")
        
        self._log(f"処理開始: {len(files)}個のファイルを処理します")
        self.password_list = []
        
        success_count = 0
        error_count = 0
        
        for file_path in files:
            try:
                self.encrypt_file(file_path, output_path)
                success_count += 1
            except Exception as e:
                error_count += 1
                self._log(f"✗ エラー: {file_path.name} - {str(e)}")
        
        self._log(f"\n処理完了: 成功 {success_count}個, エラー {error_count}個")
        
        return output_path
    
    def save_password_list(self, output_file, format='csv'):
        """パスワードリストをファイルに保存"""
        output_path = Path(output_file)
        
        if format.lower() == 'csv':
            with open(output_path, 'w', newline='', encoding='utf-8') as f:
                writer = csv.DictWriter(f, fieldnames=['元ファイル名', 'ZIPファイル名', 'パスワード', '作成日時'])
                writer.writeheader()
                for item in self.password_list:
                    writer.writerow({
                        '元ファイル名': item['original'],
                        'ZIPファイル名': item['zip'],
                        'パスワード': item['password'],
                        '作成日時': item['created_at']
                    })
        
        elif format.lower() == 'json':
            data = {
                'created_at': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'total_files': len(self.password_list),
                'files': [
                    {
                        'original': item['original'],
                        'zip': item['zip'],
                        'password': item['password'],
                        'created_at': item['created_at']
                    }
                    for item in self.password_list
                ]
            }
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        
        elif format.lower() == 'txt':
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("=" * 60 + "\n")
                f.write("パスワード対応表\n")
                f.write("=" * 60 + "\n")
                f.write(f"作成日時: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"総ファイル数: {len(self.password_list)}\n")
                f.write("=" * 60 + "\n\n")
                
                for idx, item in enumerate(self.password_list, 1):
                    f.write(f"[{idx}] {item['zip']}\n")
                    f.write(f"    パスワード: {item['password']}\n")
                    f.write(f"    元ファイル: {item['original']}\n")
                    f.write(f"    作成日時: {item['created_at']}\n\n")
        
        self._log(f"パスワードリストを保存しました: {output_path}")
    
    def load_password_list(self, password_file):
        """パスワードリストファイルを読み込む"""
        password_path = Path(password_file)
        password_map = {}  # {zipファイル名: パスワード} の辞書
        
        if not password_path.exists():
            raise FileNotFoundError(f"パスワードリストファイルが見つかりません: {password_path}")
        
        self._log(f"[DEBUG] パスワードリストファイルを読み込み中: {password_path}")
        
        # ファイル拡張子で形式を判定
        ext = password_path.suffix.lower()
        
        if ext == '.csv':
            with open(password_path, 'r', encoding='utf-8', newline='') as f:
                reader = csv.DictReader(f)
                fieldnames = reader.fieldnames
                self._log(f"[DEBUG] CSVフィールド名: {fieldnames}")
                for row in reader:
                    zip_name = row.get('ZIPファイル名', row.get('zip', ''))
                    password = row.get('パスワード', row.get('password', ''))
                    # CSVの引用符を除去
                    if password.startswith('"') and password.endswith('"'):
                        password = password[1:-1]
                    if zip_name and password:
                        password_map[zip_name] = password
                        self._log(f"[DEBUG] パスワード読み込み: {zip_name} -> ***")
                    else:
                        self._log(f"[DEBUG] 警告: 行をスキップ (zip_name={zip_name}, password={bool(password)})")
        
        elif ext == '.json':
            with open(password_path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                files = data.get('files', [])
                for item in files:
                    zip_name = item.get('zip', '')
                    password = item.get('password', '')
                    if zip_name and password:
                        password_map[zip_name] = password
                        self._log(f"[DEBUG] パスワード読み込み: {zip_name} -> ***")
        
        elif ext == '.txt':
            # .txtファイルでも、CSV形式かテキスト形式かを判定
            # 最初の行を読んで判定
            with open(password_path, 'r', encoding='utf-8') as f:
                first_line = f.readline()
                f.seek(0)  # ファイルポインタを先頭に戻す
                
                # CSV形式の可能性をチェック（カンマが含まれている、またはヘッダー行がある）
                if ',' in first_line or 'ZIPファイル名' in first_line or 'zip' in first_line.lower():
                    # CSV形式として読み込む
                    try:
                        reader = csv.DictReader(f)
                        fieldnames = reader.fieldnames
                        self._log(f"[DEBUG] CSVフィールド名: {fieldnames}")
                        for row in reader:
                            zip_name = row.get('ZIPファイル名', row.get('zip', ''))
                            password = row.get('パスワード', row.get('password', ''))
                            # CSVの引用符を除去
                            if password.startswith('"') and password.endswith('"'):
                                password = password[1:-1]
                            if zip_name and password:
                                password_map[zip_name] = password
                                self._log(f"[DEBUG] パスワード読み込み: {zip_name} -> ***")
                            else:
                                self._log(f"[DEBUG] 警告: 行をスキップ (zip_name={zip_name}, password={bool(password)})")
                    except Exception as e:
                        self._log(f"[DEBUG] CSVとして読み込み失敗、テキスト形式として試行: {str(e)}")
                        # CSVとして読み込めなかった場合はテキスト形式として処理
                        f.seek(0)
                        content = f.read()
                        import re
                        # パターン: [数字] zipファイル名\n    パスワード: パスワード
                        pattern = r'\[(\d+)\]\s+([^\n]+)\n\s+パスワード:\s+([^\n]+)'
                        matches = re.findall(pattern, content)
                        for match in matches:
                            zip_name = match[1].strip()
                            password = match[2].strip()
                            if zip_name and password:
                                password_map[zip_name] = password
                                self._log(f"[DEBUG] パスワード読み込み: {zip_name} -> ***")
                else:
                    # テキスト形式として処理
                    content = f.read()
                    import re
                    # パターン: [数字] zipファイル名\n    パスワード: パスワード
                    pattern = r'\[(\d+)\]\s+([^\n]+)\n\s+パスワード:\s+([^\n]+)'
                    matches = re.findall(pattern, content)
                    for match in matches:
                        zip_name = match[1].strip()
                        password = match[2].strip()
                        if zip_name and password:
                            password_map[zip_name] = password
                            self._log(f"[DEBUG] パスワード読み込み: {zip_name} -> ***")
        
        else:
            # 拡張子がない場合はCSVとして試す
            try:
                with open(password_path, 'r', encoding='utf-8', newline='') as f:
                    reader = csv.DictReader(f)
                    fieldnames = reader.fieldnames
                    self._log(f"[DEBUG] CSVフィールド名: {fieldnames}")
                    for row in reader:
                        zip_name = row.get('ZIPファイル名', row.get('zip', ''))
                        password = row.get('パスワード', row.get('password', ''))
                        if password.startswith('"') and password.endswith('"'):
                            password = password[1:-1]
                        if zip_name and password:
                            password_map[zip_name] = password
                            self._log(f"[DEBUG] パスワード読み込み: {zip_name} -> ***")
            except Exception as e:
                raise ValueError(f"パスワードリストファイルの形式が不明です: {password_path} ({str(e)})")
        
        self._log(f"[DEBUG] 読み込まれたパスワード数: {len(password_map)}")
        return password_map
    
    def decrypt_file(self, archive_path, output_folder, password, create_subfolder=False):
        """1つの7zファイルを解凍"""
        archive_path = Path(archive_path)
        output_path = Path(output_folder)
        
        if not archive_path.exists():
            raise FileNotFoundError(f"アーカイブファイルが見つかりません: {archive_path}")
        
        # 出力フォルダの決定
        if create_subfolder:
            # アーカイブファイル名（拡張子なし）のフォルダを作成
            subfolder_name = archive_path.stem
            final_output = output_path / subfolder_name
        else:
            final_output = output_path
        
        final_output.mkdir(parents=True, exist_ok=True)
        
        # 7zipコマンドの構築
        cmd = [
            str(self.sevenzip_path),
            'x',  # 解凍
            str(archive_path),  # アーカイブファイル（絶対パス）
            f'-p{password}',  # パスワード
            '-y',  # すべてYes
            f'-o{final_output}'  # 出力先
        ]
        
        if self.verbose:
            self._log(f"[DEBUG] 解凍コマンド: {' '.join(cmd[:2])} -p*** -y -o{final_output}")
        
        try:
            encoding = 'cp932' if sys.platform == 'win32' else 'utf-8'
            # Windowsでコマンドプロンプトウィンドウを表示しない
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=300,
                encoding=encoding,
                errors='replace',
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == 'win32' else 0
            )
            
            if result.returncode != 0:
                error_msg = result.stderr.strip() if result.stderr.strip() else result.stdout.strip()
                if not error_msg:
                    error_msg = f"不明なエラー（リターンコード: {result.returncode}）"
                raise RuntimeError(f"7zipエラー: {error_msg}")
            
            self._log(f"✓ {archive_path.name} → {final_output}")
            return final_output
            
        except subprocess.TimeoutExpired:
            raise RuntimeError(f"タイムアウト: {archive_path.name}の解凍が長すぎます")
        except Exception as e:
            raise RuntimeError(f"エラー: {archive_path.name} - {str(e)}")
    
    def decrypt_folder(self, archive_folder, output_folder, password_file, create_subfolder=False):
        """フォルダ内の全7zファイルを解凍"""
        archive_path = Path(archive_folder)
        base_output_path = Path(output_folder)
        
        if not archive_path.exists():
            raise FileNotFoundError(f"フォルダが見つかりません: {archive_path}")
        
        if not archive_path.is_dir():
            raise ValueError(f"フォルダではありません: {archive_path}")
        
        # 出力フォルダの決定
        if create_subfolder:
            # 1つの新しいフォルダを作成（フォルダ名は「解凍_日時」など）
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            output_path = base_output_path / f"解凍_{timestamp}"
        else:
            # ユーザーが指定したフォルダに直接解凍
            output_path = base_output_path
        
        # 出力フォルダを作成
        output_path.mkdir(parents=True, exist_ok=True)
        
        # パスワードリストを読み込む
        password_map = self.load_password_list(password_file)
        
        # 7zファイル一覧を取得
        archives = [f for f in archive_path.iterdir() if f.is_file() and f.suffix.lower() == '.7z']
        
        if not archives:
            raise ValueError(f"7zファイルが見つかりません: {archive_path}")
        
        self._log(f"処理開始: {len(archives)}個の7zファイルを解凍します")
        if create_subfolder:
            self._log(f"出力先: {output_path}")
        
        success_count = 0
        error_count = 0
        
        # すべての7zファイルを同じフォルダに解凍（create_subfolderは常にFalseで呼び出す）
        # デバッグ: 読み込まれたパスワードマップのキーを表示
        self._log(f"[DEBUG] パスワードマップのキー: {list(password_map.keys())}")
        self._log(f"[DEBUG] 7zファイル一覧: {[a.name for a in archives]}")
        
        for archive in archives:
            try:
                password = password_map.get(archive.name)
                if not password:
                    self._log(f"✗ 警告: {archive.name}のパスワードが見つかりません")
                    self._log(f"[DEBUG] パスワードマップには以下のキーがあります: {list(password_map.keys())}")
                    error_count += 1
                    continue
                
                # 常に同じフォルダに解凍（create_subfolder=False）
                self.decrypt_file(archive, output_path, password, create_subfolder=False)
                success_count += 1
            except Exception as e:
                error_count += 1
                self._log(f"✗ エラー: {archive.name} - {str(e)}")
        
        self._log(f"\n処理完了: 成功 {success_count}個, エラー {error_count}個")
        
        return output_path


def run_cli_mode(args):
    """CLIモードで実行"""
    try:
        # 7zipのパスを確認
        sevenzip_path = args.sevenzip_path or ZipEncryptor()._find_7zip()
        if not sevenzip_path:
            print("エラー: 7-Zipが見つかりません。")
            print("7-Zipをインストールするか、--7z-pathでパスを指定してください。")
            sys.exit(1)
        
        # 暗号化処理
        encryptor = ZipEncryptor(
            password_length=args.length,
            sevenzip_path=sevenzip_path,
            verbose=args.verbose
        )
        
        output_folder = encryptor.encrypt_folder(args.input, args.output)
        encryptor.save_password_list(args.password_list, format=args.format)
        
        print(f"\n✓ 処理完了!")
        print(f"  出力フォルダ: {output_folder}")
        print(f"  パスワードリスト: {args.password_list}")
        print(f"  処理ファイル数: {len(encryptor.password_list)}")
        
    except Exception as e:
        print(f"エラー: {str(e)}", file=sys.stderr)
        sys.exit(1)


def run_gui_mode():
    """GUIモードで実行"""
    if not GUI_AVAILABLE:
        print("エラー: GUIモードを使用するにはtkinterが必要です。")
        print("CLIモードを使用してください: python zippest.py -h")
        sys.exit(1)
    
    root = tk.Tk()
    app = ZipEncryptorGUI(root)
    root.mainloop()


class ZipEncryptorGUI:
    """GUIアプリケーションクラス"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("ZIPPEST - ファイル暗号化・解凍ツール")
        self.root.geometry("650x700")
        self.root.resizable(True, True)
        
        # 変数（圧縮モード用）
        self.input_folder = tk.StringVar()
        self.output_folder = tk.StringVar()
        self.password_file_path = tk.StringVar()  # パスワードファイルのフルパス
        self.format_var = tk.StringVar(value="csv")
        self.password_length = tk.IntVar(value=32)
        self.verbose = tk.BooleanVar(value=True)
        self.create_subfolder_encrypt = tk.BooleanVar(value=False)
        
        # 変数（解凍モード用）
        self.archive_folder = tk.StringVar()
        self.extract_folder = tk.StringVar()
        self.password_list_file = tk.StringVar()
        self.create_subfolder_extract = tk.BooleanVar(value=False)
        
        self.encryptor = None
        self.create_widgets()
        
        # 7zipの確認
        sevenzip_path = ZipEncryptor()._find_7zip()
        if not sevenzip_path:
            messagebox.showerror(
                "エラー",
                "7-Zipが見つかりません。\n7-Zipをインストールしてください。"
            )
    
    def create_widgets(self):
        """GUIウィジェットを作成"""
        # ノートブック（タブ）を作成
        notebook = ttk.Notebook(self.root)
        notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        
        # 圧縮タブ
        encrypt_frame = ttk.Frame(notebook, padding="10")
        notebook.add(encrypt_frame, text="圧縮")
        self.create_encrypt_tab(encrypt_frame)
        
        # 解凍タブ
        decrypt_frame = ttk.Frame(notebook, padding="10")
        notebook.add(decrypt_frame, text="解凍")
        self.create_decrypt_tab(decrypt_frame)
        
        # グリッドの重み設定
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
    
    def create_encrypt_tab(self, parent):
        """圧縮タブのウィジェットを作成"""
        row = 0
        
        # 入力フォルダ選択
        ttk.Label(parent, text="入力フォルダ:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(parent, textvariable=self.input_folder, width=50).grid(row=row, column=1, padx=5, pady=5)
        ttk.Button(parent, text="参照...", command=self.browse_input_folder).grid(row=row, column=2, pady=5)
        row += 1
        
        # 出力フォルダ選択
        ttk.Label(parent, text="出力フォルダ:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(parent, textvariable=self.output_folder, width=50).grid(row=row, column=1, padx=5, pady=5)
        ttk.Button(parent, text="参照...", command=self.browse_output_folder).grid(row=row, column=2, pady=5)
        row += 1
        
        ttk.Label(parent, text="(空欄: 入力フォルダと同じ場所)", font=('', 8)).grid(row=row, column=1, sticky=tk.W, padx=5)
        row += 1
        
        # 新規フォルダ作成チェックボックス
        ttk.Checkbutton(parent, text="新規フォルダを作成してそこに保存", variable=self.create_subfolder_encrypt).grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=5)
        row += 1
        
        # パスワードリストファイル保存場所
        ttk.Label(parent, text="パスワードリスト保存先:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(parent, textvariable=self.password_file_path, width=50).grid(row=row, column=1, padx=5, pady=5)
        ttk.Button(parent, text="参照...", command=self.browse_password_file_save).grid(row=row, column=2, pady=5)
        row += 1
        
        ttk.Label(parent, text="(空欄: 出力フォルダに password_list.txt として保存)", font=('', 8)).grid(row=row, column=1, sticky=tk.W, padx=5)
        row += 1
        
        # 出力形式
        format_frame = ttk.Frame(parent)
        format_frame.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=5)
        ttk.Label(format_frame, text="出力形式:").grid(row=0, column=0, padx=5)
        ttk.Radiobutton(format_frame, text="CSV", variable=self.format_var, value="csv").grid(row=0, column=1, padx=5)
        ttk.Radiobutton(format_frame, text="JSON", variable=self.format_var, value="json").grid(row=0, column=2, padx=5)
        ttk.Radiobutton(format_frame, text="TXT", variable=self.format_var, value="txt").grid(row=0, column=3, padx=5)
        row += 1
        
        # パスワード長さ
        length_frame = ttk.Frame(parent)
        length_frame.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=5)
        ttk.Label(length_frame, text="パスワード長さ:").grid(row=0, column=0, padx=5)
        ttk.Spinbox(length_frame, from_=8, to=128, textvariable=self.password_length, width=10).grid(row=0, column=1, padx=5)
        ttk.Label(length_frame, text="文字").grid(row=0, column=2, padx=5)
        row += 1
        
        # 詳細ログ
        ttk.Checkbutton(parent, text="詳細ログを表示", variable=self.verbose).grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=5)
        row += 1
        
        # ボタン
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=row, column=0, columnspan=3, pady=10)
        ttk.Button(button_frame, text="実行", command=self.execute_encrypt, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="キャンセル", command=self.root.quit, width=15).pack(side=tk.LEFT, padx=5)
        row += 1
        
        # 進捗バー
        ttk.Label(parent, text="進捗:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(parent, variable=self.progress_var, maximum=100, length=400)
        self.progress_bar.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=5)
        row += 1
        
        self.progress_label = ttk.Label(parent, text="待機中...")
        self.progress_label.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=2)
        row += 1
        
        # ログ表示エリア
        ttk.Label(parent, text="ログ:").grid(row=row, column=0, sticky=(tk.W, tk.N), pady=5)
        log_frame = ttk.Frame(parent)
        log_frame.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        self.log_text = scrolledtext.ScrolledText(log_frame, height=15, width=50, wrap=tk.WORD)
        self.log_text.pack(fill=tk.BOTH, expand=True)
        row += 1
        
        # グリッドの重み設定
        parent.columnconfigure(1, weight=1)
        parent.rowconfigure(row-1, weight=1)
    
    def create_decrypt_tab(self, parent):
        """解凍タブのウィジェットを作成"""
        row = 0
        
        # 解凍対象フォルダ選択
        ttk.Label(parent, text="7zファイルがあるフォルダ:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(parent, textvariable=self.archive_folder, width=50).grid(row=row, column=1, padx=5, pady=5)
        ttk.Button(parent, text="参照...", command=self.browse_archive_folder).grid(row=row, column=2, pady=5)
        row += 1
        
        # 解凍先フォルダ選択
        ttk.Label(parent, text="解凍先フォルダ:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(parent, textvariable=self.extract_folder, width=50).grid(row=row, column=1, padx=5, pady=5)
        ttk.Button(parent, text="参照...", command=self.browse_extract_folder).grid(row=row, column=2, pady=5)
        row += 1
        
        # 新規フォルダ作成チェックボックス（解凍モード）
        ttk.Checkbutton(parent, text="新しいフォルダを作成してそこにすべてのファイルを解凍", variable=self.create_subfolder_extract).grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=5)
        row += 1
        
        # パスワードリストファイル選択
        ttk.Label(parent, text="パスワードリストファイル:").grid(row=row, column=0, sticky=tk.W, pady=5)
        ttk.Entry(parent, textvariable=self.password_list_file, width=50).grid(row=row, column=1, padx=5, pady=5)
        ttk.Button(parent, text="参照...", command=self.browse_password_list_file).grid(row=row, column=2, pady=5)
        row += 1
        
        # ボタン
        button_frame = ttk.Frame(parent)
        button_frame.grid(row=row, column=0, columnspan=3, pady=10)
        ttk.Button(button_frame, text="解凍実行", command=self.execute_decrypt, width=15).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="キャンセル", command=self.root.quit, width=15).pack(side=tk.LEFT, padx=5)
        row += 1
        
        # 進捗バー（解凍用）
        ttk.Label(parent, text="進捗:").grid(row=row, column=0, sticky=tk.W, pady=5)
        self.progress_var_decrypt = tk.DoubleVar()
        self.progress_bar_decrypt = ttk.Progressbar(parent, variable=self.progress_var_decrypt, maximum=100, length=400)
        self.progress_bar_decrypt.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E), padx=5, pady=5)
        row += 1
        
        self.progress_label_decrypt = ttk.Label(parent, text="待機中...")
        self.progress_label_decrypt.grid(row=row, column=0, columnspan=3, sticky=tk.W, pady=2)
        row += 1
        
        # ログ表示エリア（解凍用）
        ttk.Label(parent, text="ログ:").grid(row=row, column=0, sticky=(tk.W, tk.N), pady=5)
        log_frame_decrypt = ttk.Frame(parent)
        log_frame_decrypt.grid(row=row, column=1, columnspan=2, sticky=(tk.W, tk.E, tk.N, tk.S), padx=5, pady=5)
        self.log_text_decrypt = scrolledtext.ScrolledText(log_frame_decrypt, height=15, width=50, wrap=tk.WORD)
        self.log_text_decrypt.pack(fill=tk.BOTH, expand=True)
        row += 1
        
        # グリッドの重み設定
        parent.columnconfigure(1, weight=1)
        parent.rowconfigure(row-1, weight=1)
    
    def browse_input_folder(self):
        """入力フォルダを選択"""
        folder = filedialog.askdirectory(title="入力フォルダを選択")
        if folder:
            self.input_folder.set(folder)
    
    def browse_output_folder(self):
        """出力フォルダを選択"""
        folder = filedialog.askdirectory(title="出力フォルダを選択")
        if folder:
            self.output_folder.set(folder)
    
    def browse_password_file_save(self):
        """パスワードリストファイルの保存場所を選択"""
        # ファイル形式に応じた拡張子を決定
        format_ext = {
            'csv': '.csv',
            'json': '.json',
            'txt': '.txt'
        }
        ext = format_ext.get(self.format_var.get(), '.txt')
        
        file = filedialog.asksaveasfilename(
            title="パスワードリストファイルの保存先を選択",
            defaultextension=ext,
            filetypes=[
                ("CSVファイル", "*.csv"),
                ("JSONファイル", "*.json"),
                ("テキストファイル", "*.txt"),
                ("すべてのファイル", "*.*")
            ]
        )
        if file:
            self.password_file_path.set(file)
    
    def log(self, message):
        """ログを追加"""
        self.log_text.insert(tk.END, message + "\n")
        self.log_text.see(tk.END)
        self.root.update()
    
    def browse_archive_folder(self):
        """7zファイルがあるフォルダを選択"""
        folder = filedialog.askdirectory(title="7zファイルがあるフォルダを選択")
        if folder:
            self.archive_folder.set(folder)
    
    def browse_extract_folder(self):
        """解凍先フォルダを選択"""
        folder = filedialog.askdirectory(title="解凍先フォルダを選択")
        if folder:
            self.extract_folder.set(folder)
    
    def browse_password_list_file(self):
        """パスワードリストファイルを選択"""
        file = filedialog.askopenfilename(
            title="パスワードリストファイルを選択",
            filetypes=[("すべてのファイル", "*.*"), ("CSVファイル", "*.csv"), ("JSONファイル", "*.json"), ("テキストファイル", "*.txt")]
        )
        if file:
            self.password_list_file.set(file)
    
    def execute_encrypt(self):
        """暗号化処理を実行"""
        if not self.input_folder.get():
            messagebox.showerror("エラー", "入力フォルダを選択してください。")
            return
        
        input_path = Path(self.input_folder.get())
        if not input_path.exists():
            messagebox.showerror("エラー", "入力フォルダが見つかりません。")
            return
        
        # 出力フォルダ
        output_folder = self.output_folder.get().strip() if self.output_folder.get().strip() else None
        
        try:
            self.log_text.delete(1.0, tk.END)
            self.log("処理を開始します...")
            self.progress_var.set(0)
            self.root.update()
            
            # 7zipのパスを確認
            sevenzip_path = ZipEncryptor()._find_7zip()
            if not sevenzip_path:
                messagebox.showerror("エラー", "7-Zipが見つかりません。")
                return
            
            # 暗号化処理
            self.encryptor = ZipEncryptor(
                password_length=self.password_length.get(),
                sevenzip_path=sevenzip_path,
                verbose=True
            )
            
            # カスタムログ関数を設定
            original_log = self.encryptor._log
            def custom_log(msg):
                original_log(msg)
                self.log(msg)
            self.encryptor._log = custom_log
            
            # ファイル数を取得
            files = [f for f in input_path.iterdir() if f.is_file()]
            total_files = len(files)
            
            if total_files == 0:
                messagebox.showerror("エラー", "処理するファイルが見つかりません。")
                return
            
            self.log(f"処理対象ファイル数: {total_files}個")
            
            # フォルダを処理（進捗を表示しながら）
            self.progress_var.set(10)
            self.progress_label.config(text="ファイルを処理中...")
            self.root.update()
            
            output_path = self.encryptor.encrypt_folder(input_path, output_folder, create_subfolder=self.create_subfolder_encrypt.get())
            
            # パスワードリストファイルのパスを決定
            password_file_path_str = self.password_file_path.get().strip()
            if password_file_path_str:
                password_file_path = Path(password_file_path_str)
            else:
                # パスワードファイルパスが指定されていない場合、出力フォルダに保存
                format_ext = {
                    'csv': '.csv',
                    'json': '.json',
                    'txt': '.txt'
                }
                ext = format_ext.get(self.format_var.get(), '.txt')
                password_file_path = output_path / f"password_list{ext}"
            
            # 進捗更新
            self.progress_var.set(80)
            self.progress_label.config(text="パスワードリストを保存中...")
            self.root.update()
            
            # パスワードリストを保存
            self.encryptor.save_password_list(password_file_path, format=self.format_var.get())
            
            # 進捗完了
            self.progress_var.set(100)
            self.progress_label.config(text="完了!")
            
            self.log(f"\n✓ 処理完了!")
            self.log(f"  出力フォルダ: {output_path}")
            self.log(f"  パスワードリスト: {password_file_path}")
            self.log(f"  処理ファイル数: {len(self.encryptor.password_list)}")
            
            messagebox.showinfo(
                "完了",
                f"処理が完了しました。\n\n"
                f"処理ファイル数: {len(self.encryptor.password_list)}個\n"
                f"出力フォルダ: {output_path}\n"
                f"パスワードリスト: {password_file_path}"
            )
            
        except Exception as e:
            self.log(f"エラー: {str(e)}")
            messagebox.showerror("エラー", f"処理中にエラーが発生しました:\n{str(e)}")
    
    def execute_decrypt(self):
        """解凍処理を実行"""
        if not self.archive_folder.get():
            messagebox.showerror("エラー", "7zファイルがあるフォルダを選択してください。")
            return
        
        if not self.extract_folder.get():
            messagebox.showerror("エラー", "解凍先フォルダを選択してください。")
            return
        
        if not self.password_list_file.get():
            messagebox.showerror("エラー", "パスワードリストファイルを選択してください。")
            return
        
        archive_path = Path(self.archive_folder.get())
        if not archive_path.exists():
            messagebox.showerror("エラー", "7zファイルがあるフォルダが見つかりません。")
            return
        
        extract_path = Path(self.extract_folder.get())
        
        password_list_path = Path(self.password_list_file.get())
        if not password_list_path.exists():
            messagebox.showerror("エラー", "パスワードリストファイルが見つかりません。")
            return
        
        try:
            self.log_text_decrypt.delete(1.0, tk.END)
            self.log_decrypt("処理を開始します...")
            self.progress_var_decrypt.set(0)
            self.root.update()
            
            # 7zipのパスを確認
            sevenzip_path = ZipEncryptor()._find_7zip()
            if not sevenzip_path:
                messagebox.showerror("エラー", "7-Zipが見つかりません。")
                return
            
            # 解凍処理
            self.encryptor = ZipEncryptor(
                sevenzip_path=sevenzip_path,
                verbose=True
            )
            
            # カスタムログ関数を設定
            original_log = self.encryptor._log
            def custom_log(msg):
                original_log(msg)
                self.log_decrypt(msg)
            self.encryptor._log = custom_log
            
            # 7zファイル数を取得
            archives = [f for f in archive_path.iterdir() if f.is_file() and f.suffix.lower() == '.7z']
            total_archives = len(archives)
            
            if total_archives == 0:
                messagebox.showerror("エラー", "7zファイルが見つかりません。")
                return
            
            self.log_decrypt(f"処理対象ファイル数: {total_archives}個")
            
            # 解凍処理
            self.progress_var_decrypt.set(10)
            self.progress_label_decrypt.config(text="ファイルを解凍中...")
            self.root.update()
            
            output_path = self.encryptor.decrypt_folder(
                archive_path,
                extract_path,
                password_list_path,
                create_subfolder=self.create_subfolder_extract.get()
            )
            
            # 進捗完了
            self.progress_var_decrypt.set(100)
            self.progress_label_decrypt.config(text="完了!")
            
            self.log_decrypt(f"\n✓ 処理完了!")
            self.log_decrypt(f"  解凍先フォルダ: {output_path}")
            
            messagebox.showinfo(
                "完了",
                f"解凍が完了しました。\n\n"
                f"解凍先フォルダ: {output_path}"
            )
            
        except Exception as e:
            self.log_decrypt(f"エラー: {str(e)}")
            messagebox.showerror("エラー", f"処理中にエラーが発生しました:\n{str(e)}")
    
    def log_decrypt(self, message):
        """解凍タブにログを追加"""
        self.log_text_decrypt.insert(tk.END, message + "\n")
        self.log_text_decrypt.see(tk.END)
        self.root.update()


def main():
    """メイン関数"""
    parser = argparse.ArgumentParser(
        description='フォルダ内のファイルを個別の暗号化7zファイルに変換（ファイル名も暗号化）',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
使用例:
  # GUIモードで起動（引数なし）
  python zippest.py
  
  # CLIモードで実行
  python zippest.py -i "C:\\Users\\aiueo\\Documents\\MyFiles"
  python zippest.py -i "C:\\Users\\aiueo\\Documents\\MyFiles" -o "C:\\Users\\aiueo\\Documents\\Encrypted"
  python zippest.py -i "C:\\Users\\aiueo\\Documents\\MyFiles" -p "passwords.txt" -f json
        """
    )
    
    parser.add_argument('-i', '--input', help='入力フォルダのパス')
    parser.add_argument('-o', '--output', help='出力フォルダのパス（デフォルト: 入力フォルダ名_encrypted）')
    parser.add_argument('-p', '--password-list', dest='password_list', default='password_list.txt',
                        help='パスワードリストファイル名（デフォルト: password_list.txt）')
    parser.add_argument('-f', '--format', choices=['csv', 'json', 'txt'], default='csv',
                        help='出力形式（デフォルト: csv）')
    parser.add_argument('-l', '--length', type=int, default=32,
                        help='パスワードの長さ（デフォルト: 32）')
    parser.add_argument('--7z-path', dest='sevenzip_path',
                        help='7z.exeのパス（自動検出できない場合）')
    parser.add_argument('-v', '--verbose', action='store_true',
                        help='詳細なログを表示')
    
    args = parser.parse_args()
    
    # コマンドライン引数がある場合はCLIモード、なければGUIモード
    if args.input:
        run_cli_mode(args)
    else:
        run_gui_mode()


if __name__ == '__main__':
    main()

