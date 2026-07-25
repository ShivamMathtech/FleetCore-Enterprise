@echo off
setlocal
cd /d %~dp0\..

if not exist .venv (
  py -m venv .venv
)
call .venv\Scripts\activate
python -m pip install -r requirements.txt
pushd apps\api
python -m app.seed
start "Vehicle Rental API" cmd /k "call ..\..\.venv\Scripts\activate && uvicorn app.main:app --reload --port 8000"
popd
pushd apps\web
call npm install
call npm run dev
popd
