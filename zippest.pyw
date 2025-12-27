# -*- coding: utf-8 -*-
"""
ZIPPEST - GUI起動用ラッパー
WindowsでダブルクリックしてGUIを起動する場合はこのファイルを使用してください
コンソールウィンドウが表示されません（.pyw拡張子により）
"""

import sys
import os

# zippest.pyをインポートしてGUIを起動
script_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, script_dir)

import traceback

try:
    from zippest import run_gui_mode
    run_gui_mode()
except Exception as e:
    # エラーログをファイルに保存
    error_log_path = os.path.join(script_dir, 'error_log.txt')
    try:
        with open(error_log_path, 'w', encoding='utf-8') as f:
            f.write(f"エラーが発生しました:\n")
            f.write(f"{str(e)}\n\n")
            f.write("トレースバック:\n")
            f.write(traceback.format_exc())
    except:
        pass
    
    # エラー時はメッセージボックスで表示
    try:
        import tkinter.messagebox as messagebox
        error_msg = f"アプリケーションの起動に失敗しました:\n\n{str(e)}\n\n"
        error_msg += f"詳細は error_log.txt を確認してください。"
        messagebox.showerror("エラー", error_msg)
    except:
        # tkinterが使えない場合はコンソールに出力
        print(f"エラー: {str(e)}")
        traceback.print_exc()

