#!/bin/bash
# ZIPPEST GUI起動用シェルスクリプト
# macOS/LinuxでダブルクリックしてGUIを起動する場合はこのファイルを使用してください

# スクリプトのディレクトリに移動
cd "$(dirname "$0")"

# PythonでGUIを起動
python3 zippest.py

# エラーが発生した場合
if [ $? -ne 0 ]; then
    echo ""
    echo "エラーが発生しました。"
    echo "Pythonがインストールされているか確認してください。"
    echo ""
    read -p "Enterキーを押して終了..."
fi

