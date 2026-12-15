@echo off
setlocal
cd /d "%~dp0"
if not exist "D:\PerahuVision\.venv\Scripts\python.exe" (
  echo Python environment D:\PerahuVision\.venv tidak ditemukan.
  echo Ubah path interpreter pada file ini jika lokasi .venv berbeda.
  pause
  exit /b 1
)
"D:\PerahuVision\.venv\Scripts\python.exe" -m pip install -r requirements-local-gpu.txt
if errorlevel 1 (
  echo Instalasi dependensi gagal. Periksa pesan di atas.
  pause
  exit /b 1
)
echo Dependensi web berhasil dipasang pada environment proyek lama.
pause
