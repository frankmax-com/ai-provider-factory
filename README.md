# AI Provider Factory

Enterprise Meta-AI Router for AI DevOps Ecosystem - A centralized AI service that intelligently routes requests to optimal AI providers with automatic failover, cost optimization, and task-specific model selection.

## 🚀 Features

- **Multi-Provider Support**: 17 AI providers with 100+ models
  - VS Code LM API (Priority 1) - 11 advanced models
  - GitHub Copilot integration
  - OpenRouter (75+ models)
  - Perplexity Pro (5 sonar models)
  - OpenAI, Anthropic, Google, Mistral, Together AI
  - DeepSeek, Qwen, Meta LLaMA, AI21 Labs, Cohere

- **Intelligent Routing**: Task-specific model selection
- **Automatic Failover**: Seamless provider switching
- **Cost Optimization**: Budget management and tracking
- **Rate Limiting**: Per-provider request management
- **Caching**: Request optimization and performance
- **Enterprise Governance**: Audit trails and compliance

## 🏗️ Architecture

### Core Components
- **AI Provider Factory**: Main service orchestrator
- **Model Selector**: Intelligent model recommendation
- **Rate Limiter**: Request throttling and management
- **Cache Manager**: Response caching and optimization
- **Usage Tracker**: Cost and consumption monitoring

### Supported Task Types
- `thinking` - Complex reasoning and analysis
- `coding` - Code generation and debugging
- `writing` - Documentation and communication
- `analysis` - Data analysis and insights
- `research` - Information gathering and synthesis
- `review` - Code and document review
- `planning` - Project planning and requirements
- `conversation` - General chat and Q&A

## 🐳 Quick Start with Docker

### Prerequisites
- Docker and Docker Compose
- API keys for desired providers

### 1. Environment Setup
```bash
cp .env.example .env
# Edit .env with your API keys
```

### 2. Deploy with Resource Optimization
```bash
# Start with optimized resource limits (512MB RAM, 0.5 CPU)
docker-compose -f docker-compose-optimized.yml up --build -d
```

### 3. Verify Deployment
```bash
# Check service health
curl http://localhost:8080/health

# List available providers
curl http://localhost:8080/providers

# Test chat endpoint
curl -X POST http://localhost:8080/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "Hello AI!", "task_type": "conversation"}'
```

## 📊 API Endpoints

### Main Endpoints
- `POST /chat` - Primary AI interaction endpoint
- `GET /providers` - List available providers and models
- `GET /health` - Service health check
- `GET /usage` - Usage statistics and cost tracking

### Chat API Example
```json
{
  "message": "Generate a Python function to sort a list",
  "task_type": "coding",
  "max_tokens": 500,
  "temperature": 0.7
}
```

### Response Format
```json
{
  "response": "Generated AI response",
  "provider": "openai_free",
  "model": "gpt-4o-mini",
  "tokens_used": 150,
  "cost": 0.0001,
  "latency": 1.2,
  "cached": false,
  "request_id": "abc123"
}
```

## ⚙️ Configuration

### Provider Configuration
All providers are configured in `config/ai_providers_config.json`:
- Priority ordering (1 = highest)
- Daily usage limits
- Cost per token
- Task-specific model mapping
- Rate limits per model

### Environment Variables
Key environment variables in `.env`:
```bash
# Service Configuration
LOG_LEVEL=INFO
PORT=8080

# Provider API Keys
OPENAI_API_KEY=your-openai-key
ANTHROPIC_API_KEY=your-anthropic-key
GOOGLE_API_KEY=your-google-key
# ... other provider keys

# Resource Limits
GLOBAL_RATE_LIMIT=1000
RATE_LIMIT_WINDOW_SECONDS=3600
```

## 🧪 Testing

### Comprehensive Testing
```bash
# Run all provider tests
python complete_test.py

# Quick validation
python quick_test.py

# Performance monitoring
python monitor_performance.py
```

### Docker Testing
```bash
# Test with resource constraints
docker-compose -f docker-compose-optimized.yml up --build
python complete_test.py
```

## 📈 Monitoring

### Built-in Metrics
- Request latency and throughput
- Provider success/failure rates
- Cost tracking per provider
- Token usage statistics

### Prometheus Integration
```bash
# Access metrics
curl http://localhost:8081/metrics
```

### Grafana Dashboards
Pre-configured dashboards available in `monitoring/grafana/`

## 🔒 Security

### API Key Management
- Environment variable based configuration
- No hardcoded credentials
- Separate keys per provider

### Rate Limiting
- Global and per-provider limits
- Configurable time windows
- Automatic backoff

### Audit Trail
- Request logging and tracking
- Usage analytics
- Cost monitoring

## 🚀 Production Deployment

### Resource Requirements
- **Minimum**: 512MB RAM, 0.5 CPU cores
- **Recommended**: 1GB RAM, 1 CPU core
- **Storage**: 100MB for logs and cache

### Scaling Considerations
- Horizontal scaling with load balancer
- Redis for distributed caching
- Container orchestration ready

### Health Checks
- `/health` endpoint for load balancer
- Automatic provider health monitoring
- Graceful degradation on failures

## 📝 Development

### Local Development
```bash
# Install dependencies
pip install -r requirements.txt

# Run service
python src/ai_provider_agent.py

# Run tests
python -m pytest tests/
```

### Adding New Providers
1. Add provider configuration to `config/ai_providers_config.json`
2. Add provider type to `ProviderType` enum
3. Implement API calling method
4. Add to provider routing logic
5. Update client initialization

## 📄 License

This project is part of the frankmax.com AI DevOps ecosystem.

## 🤝 Contributing

1. Fork the repository
2. Create feature branch
3. Implement changes with tests
4. Submit pull request

## 🆘 Support

For issues and support:
- Check logs: `docker logs ai-provider-factory`
- Monitor health: `curl http://localhost:8080/health`
- Review configuration alignment: `python check_alignment.py`

---

**Enterprise AI Routing Made Simple** 🚀
