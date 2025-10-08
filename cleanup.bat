@echo off
echo 正在清理不需要的文件和目录...

REM 删除构建相关目录
if exist build rmdir build /s /q
if exist dist rmdir dist /s /q
if exist __pycache__ rmdir __pycache__ /s /q

REM 删除文档文件（保留必要的README）
if exist "DIALOG_CENTERING_IMPROVEMENT.md" del "DIALOG_CENTERING_IMPROVEMENT.md"
if exist "IMPROVEMENTS_SUMMARY.md" del "IMPROVEMENTS_SUMMARY.md"
if exist "UTF8_BOM区分対応.md" del "UTF8_BOM区分対応.md"
if exist "新機能説明.md" del "新機能説明.md"
if exist "更新说明.md" del "更新说明.md"

echo 清理完成！
echo.
echo 剩余的核心文件：
dir /b *.py *.json *.md

pause