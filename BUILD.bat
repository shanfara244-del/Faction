@echo off
REM ============================================================
REM  FrozenMap — Compile Script
REM  Adjust GAME and UTILS paths to your local UrT installation.
REM ============================================================

set MAP=ut4_frozenmap
set GAME=C:\UrbanTerror43_mapping
set Q3MAP=%GAME%\utils\q3map2_fs_20g.exe
set BSPC=%GAME%\utils\bspc.exe
set BSP_TOOL=%GAME%\utils\bsp.exe
set SRC=%~dp0src

echo === Compiling: %MAP% ===

REM --- BSP ---
echo [1/5] BSP...
start "BSP: %MAP%" /low /B /wait "%Q3MAP%" -meta -v -fs_basepath "%GAME%" -fs_game q3ut4 "%SRC%\maps\%MAP%.map"
if errorlevel 1 ( echo BSP FAILED & pause & exit /b 1 )

REM --- VIS ---
echo [2/5] VIS...
start "VIS: %MAP%" /low /B /wait "%Q3MAP%" -vis -saveprt -v -fs_basepath "%GAME%" -fs_game q3ut4 "%SRC%\maps\%MAP%.bsp"
if errorlevel 1 ( echo VIS FAILED & pause & exit /b 1 )

REM --- LIGHT ---
echo [3/5] LIGHT...
start "RAD: %MAP%" /low /B /wait "%Q3MAP%" -light -bounce 4 -fast -patchshadows -samples 2 -v -fs_basepath "%GAME%" -fs_game q3ut4 "%SRC%\maps\%MAP%.bsp"
if errorlevel 1 ( echo LIGHT FAILED & pause & exit /b 1 )

REM --- Surface Sounds ---
echo [4/5] Surface Sounds...
pushd "%SRC%\maps"
"%BSP_TOOL%" -si %MAP%.bsp %MAP%.surface
popd

REM --- BSPC (bot navigation) ---
echo [5/5] BSPC...
start "BSPC: %MAP%" /low /B /wait "%BSPC%" -forcesidesvisible -optimize -bsp2aas "%SRC%\maps\%MAP%.bsp"

echo === Done! ===
pause
