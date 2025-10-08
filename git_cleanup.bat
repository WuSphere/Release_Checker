@echo off
chcp 65001 >nul
echo ========================================
echo Git 上传准备 - 文件清理脚本
echo ========================================

echo.
echo 清理不需要的文件...

rem 删除测试CSV文件
del /q "*.csv" 2>nul
if %errorlevel%==0 echo ✓ 删除测试CSV文件

rem 删除构建脚本
del /q "build_exe.py" 2>nul
del /q "build_exe_clean.py" 2>nul
echo ✓ 删除构建脚本

rem 删除清理脚本
del /q "cleanup.bat" 2>nul
del /q "final_cleanup.bat" 2>nul
echo ✓ 删除清理脚本

rem 删除缓存目录
if exist "__pycache__" (
    rmdir /s /q "__pycache__"
    echo ✓ 删除 __pycache__ 目录
)

echo.
echo ========================================
echo 清理完成！
echo.
echo 📁 保留的文件（推荐上传到git）：
echo.
dir /b | findstr /v "git_cleanup.bat"
echo.
echo 📋 Git 上传建议：
echo   - 核心源码：release_check_gui.py, release_check.py
echo   - 配置文件：config.json  
echo   - 说明文档：README.md, PACKAGING_COMPLETE.md
echo   - 可选文件：launcher.py
echo   - 分发文件：dist/ 目录 (可选)
echo   - 便携版：ReleaseChecker_Portable/ (可选)
echo ========================================

pause