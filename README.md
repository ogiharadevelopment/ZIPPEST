# ZIPPEST - ファイル暗号化ツール

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python Version](https://img.shields.io/badge/python-3.7+-blue.svg)](https://www.python.org/downloads/)

フォルダ内の各ファイルを個別の暗号化7zファイルに変換するツールです。各7zファイルには異なるパスワードが自動生成され、ファイル名も暗号化されます（AES-256）。

## 📦 ダウンロード

- **最新リリース**: [Releases](https://github.com/ogiharadevelopment/ZIPPEST/releases)
- **ソースコード**: [GitHub Repository](https://github.com/ogiharadevelopment/ZIPPEST)

## 特徴

- 🗂️ フォルダ内の全ファイルを個別の7zファイルに暗号化
- 🔐 各7zファイルに異なるパスワードを自動生成
- 🔒 AES-256暗号化（7-Zipを使用）
- 📝 ファイル名も暗号化（ヘッダー暗号化）
- 📋 パスワード対応表を自動生成（CSV/JSON/TXT形式対応）
- 🖥️ GUIとCLIの両方に対応
- 🪟 Windows、macOS、Linux対応
- 🔓 一括解凍機能（パスワードリストから自動解凍）

## 必要な環境

- Python 3.7以上
- 7-Zip（インストール済み、PATHに含まれていること）

### 7-Zipのインストール

- **Windows**: [7-Zip公式サイト](https://www.7-zip.org/)からダウンロードしてインストール
- **macOS**: `brew install p7zip` または [公式サイト](https://www.7-zip.org/)からダウンロード
- **Linux**: パッケージマネージャーでインストール（例: `sudo apt install p7zip-full`）

## インストール

このツールはPython標準ライブラリのみを使用しているため、追加のパッケージインストールは不要です。

```bash
# リポジトリをクローン
git clone https://github.com/ogiharadevelopment/ZIPPEST.git
cd ZIPPEST
```

または、[リリースページ](https://github.com/ogiharadevelopment/ZIPPEST/releases)から最新版をダウンロードできます。

## 使い方

### GUIモード（推奨）

GUIを起動する方法は以下のいずれかです：

#### 方法1: ファイルをダブルクリック（Windows）

- **`zippest.pyw`** をダブルクリック（コンソールウィンドウが表示されません）
- **`zippest_gui.bat`** をダブルクリック

#### 方法2: コマンドラインから実行

```bash
python zippest.py
```

#### 方法3: macOS/Linuxでダブルクリック

- **`zippest_gui.sh`** をダブルクリック（実行権限が必要な場合があります）

#### GUI画面での設定

1. **入力フォルダ**: 暗号化したいファイルが入っているフォルダを選択
2. **出力フォルダ**: 7zファイルの保存先（空欄の場合は入力フォルダと同じ場所）
3. **新規フォルダを作成してそこに保存**: チェックすると、新しいフォルダを作成してそこに保存
4. **パスワードリスト保存先**: パスワード対応表の保存場所を選択（空欄の場合は出力フォルダに保存）
5. **出力形式**: CSV、JSON、TXTから選択
6. **パスワード長さ**: 生成するパスワードの文字数（デフォルト: 32文字）
7. **実行**ボタンをクリック

#### 起動方法の違い

- **`zippest.pyw`**: Windowsでダブルクリックすると、コンソールウィンドウを表示せずにGUIが起動します（推奨）
- **`zippest_gui.bat`**: WindowsでダブルクリックするとGUIが起動します（バッチファイル）
- **`zippest_gui.sh`**: macOS/LinuxでダブルクリックするとGUIが起動します（実行権限が必要な場合があります: `chmod +x zippest_gui.sh`）
- **`python zippest.py`**: コマンドラインから実行する場合

### CLIモード

コマンドライン引数を指定するとCLIモードで実行されます：

```bash
# 基本的な使用
python zippest.py -i "C:\Users\aiueo\Documents\MyFiles"

# 出力フォルダも指定
python zippest.py -i "C:\Users\aiueo\Documents\MyFiles" -o "C:\Users\aiueo\Documents\Encrypted"

# パスワードリストファイル名を指定
python zippest.py -i "C:\Users\aiueo\Documents\MyFiles" -p "passwords.txt"

# 出力形式をJSONに指定
python zippest.py -i "C:\Users\aiueo\Documents\MyFiles" -f json

# パスワード長さを変更
python zippest.py -i "C:\Users\aiueo\Documents\MyFiles" -l 64

# 詳細ログを表示
python zippest.py -i "C:\Users\aiueo\Documents\MyFiles" -v

# 7zipのパスを指定（自動検出できない場合）
python zippest.py -i "C:\Users\aiueo\Documents\MyFiles" --7z-path "C:\Program Files\7-Zip\7z.exe"
```

### コマンドラインオプション

```
-i, --input         入力フォルダのパス（必須）
-o, --output        出力フォルダのパス（デフォルト: 入力フォルダ名_encrypted）
-p, --password-list パスワードリストファイル名（デフォルト: password_list.txt）
-f, --format        出力形式 [csv|json|txt]（デフォルト: csv）
-l, --length        パスワードの長さ（デフォルト: 32文字）
--7z-path           7z.exeのパス（自動検出できない場合）
-v, --verbose       詳細なログを表示
-h, --help          ヘルプを表示
```

## 使用例

### 入力フォルダ構造

```
MyFiles/
├── document1.pdf
├── image1.jpg
├── spreadsheet.xlsx
└── notes.txt
```

### 実行後

```
MyFiles_encrypted/
├── document1.pdf.7z
├── image1.jpg.7z
├── spreadsheet.xlsx.7z
└── notes.txt.7z

password_list.txt
```

### パスワードリストの例（CSV形式）

```csv
元ファイル名,ZIPファイル名,パスワード,作成日時
document1.pdf,document1.pdf.7z,Xk9mP2qR8vN5tL7wY3zA6bC1dF4gH9j,2024-01-15 10:30:45
image1.jpg,image1.jpg.7z,M7pK3nQ9wV2rT6yU1zB5cD8eF0gH4jL2,2024-01-15 10:30:46
spreadsheet.xlsx,spreadsheet.xlsx.7z,Q2wE5rT8yU1iO4pA7sD0fG3hJ6kL9n,2024-01-15 10:30:47
notes.txt,notes.txt.7z,N4tY7uI2oP5aS8dF1gH3jK6lZ9xC0vB,2024-01-15 10:30:48
```

**注意**: CSVファイルでパスワードが引用符（`"`）で囲まれている場合がありますが、これはCSVの形式です。実際のパスワードは引用符の中身です（引用符自体は含みません）。

## ファイルの開き方（解凍方法）

このツールで作成された7zファイルは、**7-Zipアプリケーション**を使用して開く必要があります。Windowsの標準機能（エクスプローラーや「圧縮フォルダ」）では開けません。

### 解凍方法

#### 方法1: 7-Zip File Managerを使用（推奨）

1. 7-Zip File Managerを起動
2. ファイルを開く（Ctrl+O）
3. パスワードを入力
4. ファイルを選択して「解凍」をクリック

#### 方法2: コンテキストメニューから解凍

1. 7zファイルを右クリック
2. 「7-Zip」→「解凍」または「ここに解凍」を選択
3. パスワードを入力

#### 方法3: コマンドラインから解凍

```bash
7z x "ファイル名.7z" -pパスワード
```

例：
```bash
7z x "GD2.png.7z" -p"M)x#i)z$}%yJ7,53;^MDESI>:F?vhO[1"
```

⚠️ **注意**: パスワードにカンマや特殊文字が含まれている場合、引用符で囲む必要があります。

## セキュリティについて

- パスワードは`secrets`モジュールを使用して暗号学的に安全な乱数で生成されます
- デフォルトで32文字のランダムパスワードを生成（大文字、小文字、数字、記号を含む）
- 7-ZipのAES-256暗号化を使用
- ファイル名も暗号化されます（7z形式の`-mhe=on`オプション）
- **7z形式を使用**: ZIP形式ではファイル名の暗号化がサポートされていないため、7z形式を使用しています

⚠️ **重要な注意事項**:
- パスワードリストファイルは機密情報を含みます
- パスワードリストファイルは安全に保管してください
- パスワードリストファイルを他人と共有しないでください
- Gitリポジトリにはコミットしないでください（`.gitignore`に含まれています）
- 7zファイルは7-Zipアプリケーションで開く必要があります（Windowsの標準機能では開けません）

## トラブルシューティング

### 7-Zipが見つからない

```
エラー: 7-Zipが見つかりません。
```

**解決方法**:
1. 7-Zipがインストールされているか確認
2. 7-Zipのパスが環境変数PATHに含まれているか確認
3. `--7z-path`オプションで直接パスを指定

**Windows**:
```bash
python zippest.py -i "path" --7z-path "C:\Program Files\7-Zip\7z.exe"
```

**macOS/Linux**:
```bash
python zippest.py -i "path" --7z-path "/usr/local/bin/7z"
```

### 7zファイルが開けない

**エラー**: 「圧縮アーカイブフォルダエラー」または「ファイルを開けません」

**原因**: Windowsの標準機能（エクスプローラーや「圧縮フォルダ」）では7z形式のファイルを開けません。

**解決方法**:
1. 7-Zipアプリケーションがインストールされていることを確認
2. 7-Zip File Managerを使用してファイルを開く
3. または、ファイルを右クリック → 「7-Zip」→ 「解凍」を選択

### 権限エラー

ファイルやフォルダへのアクセス権限がない場合、エラーが発生する可能性があります。管理者権限で実行するか、適切な権限を設定してください。

### タイムアウトエラー

非常に大きなファイルを処理する場合、タイムアウトが発生する可能性があります。現在のタイムアウトは5分に設定されています。必要に応じてコード内のタイムアウト値を変更してください。

## ライセンス

このプロジェクトはMITライセンスの下で公開されています。詳細は[LICENSE](LICENSE)ファイルを参照してください。

## リポジトリ

- **GitHub**: https://github.com/ogiharadevelopment/ZIPPEST
- **Issues**: https://github.com/ogiharadevelopment/ZIPPEST/issues
- **Releases**: https://github.com/ogiharadevelopment/ZIPPEST/releases

## 貢献

バグ報告や機能要望は[Issues](https://github.com/ogiharadevelopment/ZIPPEST/issues)でお願いします。プルリクエストも歓迎します。

### バグ報告・機能要望の方法

1. [Issues](https://github.com/ogiharadevelopment/ZIPPEST/issues)ページにアクセス
2. 「New issue」をクリック
3. 「🐛 バグ報告」または「💡 機能要望」を選択
4. フォームに必要事項を記入して送信

フォームに沿って情報を提供していただくことで、より迅速に対応できます。

