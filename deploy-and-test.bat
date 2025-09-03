@echo off
REM AI Provider Agent Service - Resource-Constrained Testing & Deployment
REM ==================================================================

echo 🚀 AI Provider Agent Service - Resource-Constrained Deployment
echo ==================================================================

REM Cleanup previous containers
echo 🧹 Cleaning up previous deployments...
docker-compose -f docker-compose-optimized.yml down --remove-orphans
docker system prune -f

REM Build with resource constraints
echo 🔨 Building AI Provider Agent Service...
docker-compose -f docker-compose-optimized.yml build --no-cache

REM Deploy with resource limits
echo 🚀 Deploying with specific resource constraints...
echo    - AI Agent: 512MB RAM, 0.5 CPU cores
echo    - Redis: 128MB RAM, 0.2 CPU cores
echo    - Total: 640MB RAM, 0.7 CPU cores
docker-compose -f docker-compose-optimized.yml up -d

REM Wait for services to be ready
echo ⏳ Waiting for services to initialize...
timeout /t 30 /nobreak

REM Check service health
echo 🏥 Checking service health...
curl -f http://localhost:8080/health
if %errorlevel% neq 0 (
    echo ❌ Service health check failed!
    docker-compose -f docker-compose-optimized.yml logs ai-provider-agent
    goto :error
)

REM Show resource usage
echo 📊 Current resource usage:
docker stats --no-stream --format "table {{.Container}}\t{{.CPUPerc}}\t{{.MemUsage}}\t{{.MemPerc}}"

REM Test all providers
echo 🧪 Running comprehensive provider tests...
python test_ai_providers.py http://localhost:8080
if %errorlevel% neq 0 (
    echo ❌ Provider tests failed!
    goto :error
)

REM Performance monitoring
echo 📈 Performance monitoring (30 seconds)...
timeout /t 30 /nobreak & docker stats --no-stream ai-provider-agent-service ai-provider-redis

echo ✅ Deployment and testing completed successfully!
echo 🔍 Check test results in ./test_results/
echo 🌐 Service available at: http://localhost:8080
echo 📊 Health check: http://localhost:8080/health
echo 📈 Usage stats: http://localhost:8080/usage
echo 🔧 Providers: http://localhost:8080/providers

goto :end

:error
echo ❌ Deployment or testing failed!
echo 📋 Logs:
docker-compose -f docker-compose-optimized.yml logs
exit /b 1

:end
pause
