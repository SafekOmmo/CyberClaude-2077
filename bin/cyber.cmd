@echo off
rem The cyber command on Windows: starts bin\cyber with Python.
if exist "%CYBER_PYTHON%" ("%CYBER_PYTHON%" -X utf8 "%~dp0cyber" %*) else (py -3 -X utf8 "%~dp0cyber" %*)
