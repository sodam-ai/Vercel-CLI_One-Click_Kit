@echo off
chcp 949 >nul
REM 압축을 풀지 않았거나 파일이 빠진 경우 / not unzipped, or files are missing
if not exist "%~dp0lib\open_dashboard.ps1" (
    echo.
    echo [!] 압축을 먼저 풀어 주세요. 이 폴더에 필요한 파일이 없습니다.
    echo     받은 zip 파일을 마우스 오른쪽 버튼으로 눌러 "압축 풀기"를 고른 뒤,
    echo     풀린 폴더 안에서 이 파일을 다시 실행해 주세요.
    echo.
    echo     Unzip the download first, then run this file inside the new folder.
    echo.
    pause
    exit /b 1
)
REM 기본은 대시보드 창, 검은 창 메뉴는 --classic / Dashboard by default
if /i "%~1"=="--classic" goto CLASSIC
powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0lib\open_dashboard.ps1" -Tab home
if "%errorlevel%"=="0" exit /b 0
:CLASSIC
title Vercel CLI Kit - 시작하기 (Start Here)
cd /d "%~dp0"

REM ============================================
REM   한국어 안내 실행기 / Korean guide launcher.
REM   한국어 화면은 lib\start.ps1 에서 처리합니다.
REM   (All Korean UI lives in lib\start.ps1.)
REM   ** 관리자 권한 필요 없음 / No admin needed **
REM ============================================

powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0lib\start.ps1"
if %errorlevel% NEQ 0 (
    echo.
    echo [!] 한국어 안내를 열지 못했습니다. / Could not open the Korean guide.
    echo     INSTALL.bat / RUN.bat / UNINSTALL.bat 을 직접 써도 됩니다.
    echo     You can still use INSTALL.bat / RUN.bat / UNINSTALL.bat directly.
    echo.
    pause
)
exit /b 0
