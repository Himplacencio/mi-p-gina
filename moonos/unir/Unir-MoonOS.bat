@echo off
setlocal enabledelayedexpansion
chcp 65001 >nul
title Unir MoonOS
cd /d "%~dp0"
echo.
echo   ==========================================
echo      MoonOS - unir las partes de la ISO
echo   ==========================================
echo.
set "ISO="
for %%F in (moonos-*-x86_64.iso.part0) do set "ISO=%%~nF"
if not defined ISO (
  echo   No encontre las partes de MoonOS en esta carpeta.
  echo   Pon este archivo en la misma carpeta que las partes que descargaste
  echo   ^(por ejemplo, Descargas^) y vuelve a abrirlo.
  echo.
  pause
  exit /b 1
)
if not exist "%ISO%.part1" (
  echo   Falta la parte 2: %ISO%.part1
  echo   Descargala desde moonoslinux.com y ponla en esta misma carpeta.
  echo.
  pause
  exit /b 1
)
set "LISTA="%ISO%.part0""
for %%N in (1 2 3 4 5) do if exist "%ISO%.part%%N" set "LISTA=!LISTA! + "%ISO%.part%%N""
echo   Uniendo las partes... (tarda un minuto, no cierres esta ventana)
copy /b !LISTA! "%ISO%" >nul
if errorlevel 1 (
  echo   No se pudo unir. Revisa que haya espacio en el disco ^(unos 4 GB^).
  pause
  exit /b 1
)
echo   Listo: %ISO%
echo.
if exist "%ISO%.sha256" (
  echo   Revisando que la ISO haya quedado perfecta...
  for /f "tokens=1" %%H in (%ISO%.sha256) do set "ESPERADA=%%H"
  set "CALC="
  for /f "skip=1 tokens=* delims=" %%H in ('certutil -hashfile "%ISO%" SHA256') do if not defined CALC set "CALC=%%H"
  set "CALC=!CALC: =!"
  if /i "!CALC!"=="!ESPERADA!" (
    echo   [OK] La ISO esta perfecta. Ya puedes grabarla en un USB con Ventoy o Rufus.
  ) else (
    echo   [ERROR] La ISO no coincide: alguna parte se descargo mal.
    echo   Borra las partes, descargalas de nuevo y vuelve a abrir este archivo.
  )
) else (
  echo   Consejo: descarga tambien el archivo .sha256 para revisar que la ISO quedo perfecta.
)
echo.
explorer /select,"%~dp0%ISO%"
pause
