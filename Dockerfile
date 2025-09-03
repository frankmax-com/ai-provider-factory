# AI Provider Agent Service - Resource-Optimized Container
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Set environment variables for optimization
ENV PYTHONUNBUFFERED=1
ENV PYTHONDONTWRITEBYTECODE=1
ENV PIP_NO_CACHE_DIR=1
ENV PIP_DISABLE_PIP_VERSION_CHECK=1

# Install minimal system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get clean

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies with optimizations
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY src/ ./src/
COPY config/ ./config/
COPY .env .env

# Create logs directory
RUN mkdir -p /app/logs

# Set environment variables
ENV PYTHONPATH=/app
ENV AI_PROVIDER_CONFIG_PATH=/app/config/ai_providers_config.json
ENV LOG_LEVEL=INFO
ENV PORT=8080

# Create non-root user for security
RUN useradd -m -u 1000 aiagent && \
    chown -R aiagent:aiagent /app
USER aiagent

# Health check with shorter intervals for testing
HEALTHCHECK --interval=15s --timeout=10s --start-period=20s --retries=2 \
    CMD curl -f http://localhost:${PORT}/health || exit 1

# Expose ports (main service + monitoring)
EXPOSE ${PORT} 8081

# Optimize for resource constraints
# Use single worker, limited memory
CMD ["python", "-c", "import uvicorn; uvicorn.run('src.ai_provider_agent:app', host='0.0.0.0', port=8080, workers=1, access_log=False, log_level='info')"]
