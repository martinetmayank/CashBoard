@echo off
setlocal EnableExtensions

cls
pushd "%~dp0" >nul

if exist "C:\ProgramData\miniconda3\python.exe" (
    set "PYTHON=C:\ProgramData\miniconda3\python.exe"
) else (
    set "PYTHON=python"
)

echo [1/6] Sorting imports with isort...
"%PYTHON%" -m isort --profile black .
if errorlevel 1 goto :fail

echo [2/6] Sorting imports with ruff...
"%PYTHON%" -m ruff check --select I --fix --no-cache .
if errorlevel 1 goto :fail

echo [3/6] Formatting code with ruff...
"%PYTHON%" -m ruff format --no-cache .
if errorlevel 1 goto :fail

echo [4/6] Running ruff checks...
"%PYTHON%" -m ruff check --no-cache .
if errorlevel 1 goto :fail

echo [5/6] Running mypy type checks...
"%PYTHON%" -c "import importlib.util, sys; sys.exit(0 if importlib.util.find_spec('mypy') else 1)" >nul 2>&1
if errorlevel 1 (
    echo [SKIP] mypy is not installed in the current Python environment. Install with: "%PYTHON%" -m pip install mypy
) else (
    "%PYTHON%" -m mypy --cache-dir "%TEMP%\mypy_cache_cashew" .
    if errorlevel 1 goto :fail
)

echo [6/6] Compiling Python files with py_compile...
"%PYTHON%" -c "import os, pathlib, py_compile, tempfile; files = sorted(p for p in pathlib.Path('.').rglob('*.py') if not any(part.startswith('.') or part == '__pycache__' for part in p.parts)); td = tempfile.TemporaryDirectory(); [py_compile.compile(str(f), cfile=os.path.join(td.name, f'{i}.pyc'), doraise=True) for i, f in enumerate(files)]; td.cleanup(); print(f'Compiled {len(files)} Python file(s) OK')"
if errorlevel 1 goto :fail

echo.
echo All lint checks passed!
popd >nul
exit /b 0

:fail
set "ERR=%ERRORLEVEL%"
echo.
echo Lint failed with exit code %ERR%.
popd >nul
exit /b %ERR%
