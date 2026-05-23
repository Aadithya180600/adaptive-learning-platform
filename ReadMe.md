# 🎓 Adaptive Learning Platform

An intelligent AI-powered learning assistant that provides personalized educational resources using multi-agent orchestration, semantic caching, and LLM-based curriculum generation.

![Python](https://img.shields.io/badge/python-3.11+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109.0-009688.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

## 🌟 Features

### 🤖 **Multi-Agent System**
- **Intent Classifier**: Analyzes user queries to understand learning goals, time constraints, and preferred learning style
- **YouTube Agent**: Searches and validates educational videos using engagement metrics and content analysis
- **Resource Agent**: Discovers high-quality articles, documentation, and tutorials from trusted sources
- **Curriculum Agent**: Generates personalized, structured learning paths with milestones and subtopics

### ⚡ **Semantic Caching**
- Redis-based caching with 85% similarity threshold
- Reduces response time from ~5-10s to <100ms for cached queries
- Saves API costs and quota (YouTube API, OpenAI)
- Smart cache invalidation with configurable TTL

### 🎯 **Intelligent Routing**
- LangGraph-based orchestration coordinates multiple agents
- Context-aware agent activation based on user intent
- Adapts recommendations to user's skill level and available time

### 📊 **REST API**
- FastAPI backend with automatic Swagger documentation
- Structured JSON responses with video, article, and curriculum data
- Health checks and cache statistics endpoints

---

## 🏗️ Architecture

```
User Query
    ↓
┌─────────────────────────────────────┐
│  FastAPI REST API (Port 8000)       │
└─────────────┬───────────────────────┘
              ↓
    ┌─────────────────┐
    │  Redis Cache    │ ← Semantic Similarity (85%)
    │  (if hit) ⚡     │
    └────────┬────────┘
             ↓ (if miss)
┌────────────────────────────────────────┐
│     LangGraph Orchestrator             │
│  ┌──────────────────────────────────┐  │
│  │  1. Intent Classifier            │  │
│  │     ↓                            │  │
│  │  2. Agent Router                 │  │
│  │     ├─→ YouTube Agent            │  │
│  │     ├─→ Resource Agent           │  │
│  │     └─→ Curriculum Agent         │  │
│  │     ↓                            │  │
│  │  3. Response Formatter           │  │
│  └──────────────────────────────────┘  │
└────────────────────────────────────────┘
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Docker & Docker Compose
- OpenAI API key
- YouTube Data API v3 key

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/adaptive-learning-platform.git
cd adaptive-learning-platform
```

### 2. Set Up Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate it
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate     # On Windows

# Install dependencies
pip install -r requirements.txt
```

### 3. Configure Environment Variables

```bash
# Copy the template
cp .env.example .env

# Edit .env and add your API keys
nano .env
```

Required API keys:
- `OPENAI_API_KEY`: Get from [OpenAI Platform](https://platform.openai.com/api-keys)
- `YOUTUBE_API_KEY`: Get from [Google Cloud Console](https://console.cloud.google.com/apis/credentials)

Optional:
- `SERPAPI_KEY`: For web search (has free tier)

### 4. Start Database Services

```bash
# Start Redis (for caching)
docker-compose up -d redis

# Start PostgreSQL (optional, for future features)
docker-compose up -d postgres

# Verify they're running
docker ps
```

### 5. Run the API Server

```bash
# Option 1: With caching enabled (recommended)
python main_with_cache.py

# Option 2: Without caching
python main.py
```

The server will start at: **http://localhost:8000**

### 6. Test the API

**Interactive Documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

**Using curl:**
```bash
# Process a learning query
curl -X POST http://localhost:8000/api/learn \
  -H "Content-Type: application/json" \
  -d '{"query": "I want to learn Python, I have 2 weeks"}'

# Check cache statistics
curl http://localhost:8000/api/cache/stats

# Health check
curl http://localhost:8000/health
```

---

## 📖 API Endpoints

### `POST /api/learn`
Process a learning query and get personalized resources.

**Request:**
```json
{
  "query": "I want to learn Python quickly"
}
```

**Response:**
```json
{
  "success": true,
  "intent": {
    "topic": "Python",
    "time_available": "quick",
    "learning_style": "mixed",
    "user_level": "beginner"
  },
  "youtube_videos": [
    {
      "title": "Python Tutorial for Beginners",
      "channel": "Programming with Mosh",
      "url": "https://youtube.com/...",
      "quality_score": 87,
      "views": 1000000,
      "engagement_ratio": 0.035
    }
  ],
  "articles": [
    {
      "title": "Official Python Tutorial",
      "url": "https://docs.python.org/...",
      "source": "docs.python.org",
      "type": "documentation",
      "quality_score": 100
    }
  ],
  "curriculum": {
    "title": "Python Learning Path",
    "total_estimated_hours": 15,
    "milestones": [...]
  },
  "recommendation_strategy": "Short video + quick reference doc",
  "message": "Found 6 curated resources for learning Python"
}
```

### `GET /api/cache/stats`
Get cache performance statistics.

### `POST /api/cache/clear`
Clear all cached responses.

### `GET /health`
Health check endpoint.

---

## 🧪 Testing

### Run All Tests
```bash
# Test individual agents
python test_youtube_agent.py
python test_intent_classifier.py
python test_cache.py

# Test full orchestrator
python test_all_agents.py

# Test API
python test_api.py
```

### Example Queries

Try these in the API:

**Quick Learning:**
- "I want to learn Python quickly"
- "Quick overview of Docker"

**Time-Constrained:**
- "Teach me React, I have 2 weeks"
- "Learn SQL in one month"

**Structured:**
- "I need a structured course on Machine Learning"
- "Step-by-step Django tutorial for beginners"

**Style-Specific:**
- "Show me videos about JavaScript"
- "Interactive Python exercises"

---

## 🛠️ Tech Stack

### Backend
- **FastAPI**: Modern, fast web framework
- **LangGraph**: Multi-agent workflow orchestration
- **LiteLLM**: Unified LLM interface (supports OpenAI, local models, etc.)
- **Sentence-Transformers**: Local embeddings for semantic similarity

### Databases
- **Redis**: Semantic caching and session storage
- **PostgreSQL**: User data and progress tracking (optional)
- **Qdrant**: Vector database for future RAG features (optional)

### External APIs
- **YouTube Data API v3**: Video search and metadata
- **OpenAI API**: Intent classification and curriculum generation
- **SerpAPI** (optional): Web search for articles

### Libraries
- **Pydantic**: Data validation and settings
- **youtube-transcript-api**: Video content analysis
- **beautifulsoup4**: Web scraping (future feature)

---

## 📊 Performance

### Response Times

| Scenario | Time | Cost |
|----------|------|------|
| **First Request** (cache miss) | ~5-10s | ~$0.002 |
| **Cached Request** (exact match) | ~50ms | $0 |
| **Cached Request** (semantic match) | ~100ms | $0 |

### Cache Efficiency

With 85% similarity threshold:
- "I want to learn Python" ≈ "teach me Python basics" ✅
- "Learn Python" ≠ "Learn JavaScript" ❌

Typical cache hit rate: **60-80%** for similar queries

---

## 🔧 Configuration

### Environment Variables

Edit `.env` to customize:

```env
# API Keys
OPENAI_API_KEY=your_key_here
YOUTUBE_API_KEY=your_key_here

# Cache Settings
CACHE_TTL=3600                    # Cache lifetime (seconds)
SEMANTIC_CACHE_THRESHOLD=0.85     # Similarity threshold (0-1)

# Agent Settings
MAX_YOUTUBE_RESULTS=5             # Videos to search
MAX_ARTICLE_RESULTS=3             # Articles to return
VALIDATION_MIN_SCORE=40           # Minimum quality score

# LLM Settings
DEFAULT_LLM_MODEL=gpt-3.5-turbo   # Or gpt-4, ollama/llama3, etc.
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=1000
```

---

## 📁 Project Structure

```
adaptive-learning-platform/
├── agents/                      # AI Agents
│   ├── intent_classifier.py   # Analyzes user queries
│   ├── youtube_agent.py        # YouTube search & validation
│   ├── resource_agent.py       # Article/docs discovery
│   ├── curriculum_agent.py     # Learning path generation
│   └── orchestrator.py         # LangGraph workflow
├── cache/                       # Caching layer
│   └── redis_cache.py          # Semantic cache implementation
├── llm/                         # LLM utilities
│   ├── litellm_wrapper.py      # LLM interface
│   └── prompts.py              # Prompt templates
├── utils/                       # Helper functions
│   └── embeddings.py           # Sentence transformers
├── tests/                       # Unit tests
├── docker-compose.yml          # Container orchestration
├── main.py                     # FastAPI app (no cache)
├── main_with_cache.py          # FastAPI app (with cache)
├── requirements.txt            # Python dependencies
├── .env                        # Environment variables
└── README.md                   # This file
```

---

## 🚢 Deployment

### Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# Check logs
docker-compose logs -f

# Stop services
docker-compose down
```

### Cloud Deployment

**Railway / Render:**
1. Connect your GitHub repo
2. Set environment variables in dashboard
3. Deploy automatically on push

**AWS / GCP:**
- Deploy on EC2 / Compute Engine
- Use managed Redis (ElastiCache / Memorystore)
- Set up load balancing for scale

---

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

### Development Setup

```bash
# Install dev dependencies
pip install -r requirements.txt

# Run tests
pytest

# Format code
black .

# Type checking
mypy .
```

---

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **LangChain/LangGraph** for agent orchestration framework
- **Anthropic Claude** for development assistance
- **OpenAI** for GPT models
- **YouTube Data API** for video metadata
- Open source community for amazing tools

---

## 📞 Contact

For questions or support, please open an issue on GitHub.

---

**Built with ❤️ for learners everywhere**

---

## 🎯 Roadmap

### Current (v0.3.0)
- ✅ Multi-agent system
- ✅ Semantic caching
- ✅ YouTube validation
- ✅ Curriculum generation
- ✅ REST API

### Planned (v0.4.0)
- [ ] User authentication (JWT)
- [ ] PostgreSQL integration
- [ ] Progress tracking
- [ ] Favorites & bookmarks
- [ ] Email notifications

### Future (v1.0.0)
- [ ] React/Vue frontend
- [ ] Mobile app
- [ ] Real-time collaboration
- [ ] Advanced analytics
- [ ] Multi-language support
