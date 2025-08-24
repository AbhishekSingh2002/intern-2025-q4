@echo off
REM Create a new virtual environment
python -m venv venv_test

REM Activate the virtual environment
call venv_test\Scripts\activate

REM Install dependencies
pip install -r requirements.txt
pip install pytest==8.2.0 pytest-cov==4.1.0 pytest-asyncio==0.21.1

REM Run the tests
echo Running tests...
python -m pytest tests/ -v

REM Pause to see the output
pause
