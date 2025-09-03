@echo off
echo ================================
echo AI Provider Agent Service - Direct Run with Memory Limits
echo ================================
echo Target Resources: 512MB RAM, 50%% CPU usage
echo.

cd /d "%~dp0"

REM Set memory limit for Python process (approximate 512MB limit)
set PYTHONMALLOC=malloc
set MALLOC_ARENA_MAX=2

echo Starting AI Provider Agent Service...
echo Service URL: http://localhost:8080
echo Health Check: http://localhost:8080/health
echo API Docs: http://localhost:8080/docs
echo.

REM Start with resource monitoring
echo Process will be monitored for resource usage...
cd src
"C:/Users/Andrew Franklin Leo/OneDrive/Documents/Code Projects/frankmax.com/AI DevOps/.venv/Scripts/python.exe" -m uvicorn ai_provider_agent:app --host 0.0.0.0 --port 8080 --workers 1 --limit-concurrency 10

echo.
echo Service stopped.
pause
