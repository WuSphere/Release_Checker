@echo off
chcp 65001 >nul
echo ====================================
echo Release Checker 最终打包清理脚本
echo ====================================

echo.
echo 开发文件清理中...

rem 删除开发用的Python文件（保留源码用于git）
echo 保留源码文件用于git上传...

rem 删除临时文件和缓存
if exist "__pycache__" (
    rmdir /s /q "__pycache__"
    echo 删除 __pycache__ 目录
)

rem 删除CSV输出文件（测试文件）
del /q "*.csv" 2>nul
if %errorlevel%==0 echo 删除测试CSV文件

rem 删除构建脚本
del /q "build_exe.py" 2>nul
del /q "build_exe_clean.py" 2>nul
if %errorlevel%==0 echo 删除构建脚本

rem 删除cleanup.bat（这个脚本本身）
del /q "cleanup.bat" 2>nul

echo.
echo ====================================
echo 清理完成！
echo.
echo 📁 可分发文件：
echo   - ReleaseChecker_Portable\ (便携版)
echo   - dist\ReleaseChecker.exe (单独exe文件)
echo.
echo 📁 开发文件（用于git）：
echo   - release_check_gui.py
echo   - release_check.py
echo   - config.json
echo   - README.md
echo   - launcher.py
echo ====================================

pause