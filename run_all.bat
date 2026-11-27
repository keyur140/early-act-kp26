@echo off
REM EARLY-ACT KP26 - KEYUR SHAILESHKUMAR PATEL (ORCID 0009-0008-5261-043X)
REM Conducted independently; not an official Brunel University London project.
cd /d %~dp0
python -m venv .venv
call .venv\Scripts\activate.bat
python -m pip install --upgrade pip
pip install -r requirements.txt
set PYTHONPATH=src
set OMP_NUM_THREADS=1
set OPENBLAS_NUM_THREADS=1
set MKL_NUM_THREADS=1
python -m pytest -q || goto :err
python -m earlyact validate || goto :err
python -m earlyact fetch --region east_africa --last-year 2019 || goto :err
python -m earlyact run --region east_africa || goto :err
python -m earlyact hash-code
echo Done. Open the newest folder in runs\: reports\report.pdf and site\index.html
goto :eof
:err
echo A step failed. See the messages above and ISSUES.md.
exit /b 1
