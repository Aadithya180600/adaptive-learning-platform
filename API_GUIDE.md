# 🚀 Quick Start Guide - FastAPI Backend

## Start the API Server

### Option 1: Direct Python
```bash
python main.py
```

### Option 2: Uvicorn (recommended for development)
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The server will start at: **http://localhost:8000**

---

## 📚 Interactive API Documentation

Once the server is running, visit:

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

You can test all endpoints directly from the Swagger UI!

---

## 🧪 Test the API

### Using the test client:
```bash
python test_api.py
```

### Using curl:

**Health Check:**
```bash
curl http://localhost:8000/health
```

**Learning Query:**
```bash
curl -X POST http://localhost:8000/api/learn \
  -H "Content-Type: application/json" \
  -d '{"query": "I want to learn Python quickly"}'
```

**Get Topics:**
```bash
curl http://localhost:8000/api/topics
```

---

## 📡 Available Endpoints

### `GET /`
Root endpoint with API information

### `GET /health`
Health check - returns system status and loaded agents

### `POST /api/learn`
**Main endpoint** - Process learning query

Request body:
```json
{
  "query": "I want to learn Python quickly",
  "user_id": "optional_user_id"
}
```

Response:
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
      "title": "Python Tutorial",
      "channel": "Programming with Mosh",
      "url": "https://youtube.com/...",
      "quality_score": 87,
      "views": 1000000,
      "engagement_ratio": 0.035
    }
  ],
  "recommendation_strategy": "Short video + quick reference doc",
  "message": "Found 3 curated resources for learning Python"
}
```

### `GET /api/topics`
Get list of popular learning topics

### `GET /api/stats`
Get platform statistics (placeholder)

---

## 🔧 Configuration

Edit `.env` file:
```env
OPENAI_API_KEY=your_key_here
YOUTUBE_API_KEY=your_key_here
API_HOST=0.0.0.0
API_PORT=8000
```

---

## 🎯 Example Queries

Try these in the Swagger UI or via curl:

1. **Quick Learning:**
   - "I want to learn Python quickly"
   - "Quick overview of React"

2. **Time-Constrained:**
   - "Teach me Docker, I have 2 weeks"
   - "Learn SQL in one month"

3. **Structured Learning:**
   - "I need a structured course on Machine Learning"
   - "Step-by-step guide to Django"

4. **Style-Specific:**
   - "Show me videos about JavaScript"
   - "Interactive Python exercises"

---

## 🐛 Troubleshooting

**Port already in use:**
```bash
# Use a different port
uvicorn main:app --reload --port 8001
```

**API keys not found:**
- Make sure `.env` file exists in project root
- Check that API keys are set correctly

**Module not found:**
```bash
# Install in editable mode
pip install -e .
```

---

## 🚢 Next Steps

- Add Resource Agent for article search
- Add Curriculum Agent for learning paths
- Add Redis caching
- Add user authentication
- Deploy to production
