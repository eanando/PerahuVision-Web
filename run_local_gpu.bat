@echo off
setlocal
cd /d "%~dp0"
if not exist "D:\PerahuVision\.venv\Scripts\python.exe" (
  echo Python environment D:\PerahuVision\.venv tidak ditemukan.
  echo Ubah path interpreter pada file ini jika lokasi .venv berbeda.
  pause
  exit /b 1
)
"D:\PerahuVision\.venv\Scripts\python.exe" -m uvicorn server:app --host 127.0.0.1 --port 7860
pause
