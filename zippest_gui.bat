@echo off
REM ZIPPEST GUI起動用バッチファイル
REM このファイルをダブルクリックするとGUIが起動します

pythonw zippest.py

REM エラーが発生した場合の処理
if errorlevel 1 (
    echo.
    echo エラーが発生しました。
    echo Pythonがインストールされているか確認してください。
    echo.
    pause
)

