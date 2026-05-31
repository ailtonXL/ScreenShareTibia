@echo off
setlocal

set "PY_SCRIPT=%~dp0TelaTransparenteTibia.py"
set "DEFAULT_OPACITY=210"

if not exist "%PY_SCRIPT%" (
	echo Script nao encontrado em "%PY_SCRIPT%".
	echo Verifique se o arquivo TelaTransparenteTibia.py esta na mesma pasta deste .bat.
	echo.
	pause
	exit /b 1
)

echo Listando janelas abertas...
python "%PY_SCRIPT%" --listar

echo.
set /p "WINDOW_TITLE=Digite o titulo ou parte do titulo da janela do Tibia: "

if "%WINDOW_TITLE%"=="" (
	echo Nenhum titulo informado. Encerrando.
	echo.
	pause
	exit /b 1
)

set /p "OPACITY=Digite a opacidade (0-255) ou pressione Enter para %DEFAULT_OPACITY%: "

if "%OPACITY%"=="" (
	set "OPACITY=%DEFAULT_OPACITY%"
)

echo.
echo Atalhos disponiveis enquanto o script estiver aberto:
echo Ctrl+Shift+T = alternar transparencia
echo Ctrl+Shift+Q = restaurar e sair
echo.

python "%PY_SCRIPT%" --alternar "%WINDOW_TITLE%" "%OPACITY%"

echo.
pause