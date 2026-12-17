@echo off
cd /d %~dp0
if not exist .venv py -3 -m venv .venv
call .venv\Scripts\activate
python -m pip install --upgrade pip
pip install -r requirements.txt
if not exist .env copy .env.example .env
echo.
echo FIRST TIME ONLY: edit .env and create the MySQL database.
echo Then run: python database\seed_data.py
echo After seeding, run this file again to start the website.
pause
python app.py
