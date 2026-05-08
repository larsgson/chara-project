# API Endpoints - The Chara RAG Project

This document lists all available API endpoints in the web interface.

## Base URL

- **Local Development**: `http://localhost:8000`
- **Docker**: `http://localhost:8000`
- **Production**: Your domain (e.g., `https://rag.charaproject.com`)

## Endpoints

### Main Interface

#### `GET /`
Returns the main HTML web interface.

**Response**: HTML page

---

### Query Endpoints

#### `POST /query` or `POST /api/query`
Query the RAG system with a question.

**Request Body**:
```json
{
  "question": "What is The Chara Project?",
  "n_results": 5
}
```

**Response**:
```json
{
  "query": "What is The Chara Project?",
  "answer": "The Chara Project is...",
  "sources": [
    {
      "url": "https://...",
      "title": "...",
      "content": "..."
    }
  ],
  "confidence": 0.85,
  "generated_at": "2025-01-29T10:30:00"
}
```

---

### System Status

#### `GET /status` or `GET /api/status`
Get system status and statistics.

**Response**:
```json
{
  "status": "operational",
  "system_info": {
    "total_documents": 150,
    "embedding_model": "all-MiniLM-L6-v2",
    "use_openai": true
  }
}
```

---

### Health Check

#### `GET /health` or `GET /api/health`
Health check endpoint for monitoring and Docker health checks.

**Response**:
```json
{
  "status": "healthy",
  "timestamp": "2025-01-29T10:30:00"
}
```

---

### Examples

#### `GET /examples` or `GET /api/examples`
Get example questions to help users get started.

**Response**:
```json
{
  "examples": [
    "What is the CHARA method for Bible study?",
    "How do I choose a Bible translation?",
    "How can I engage my neighbor in Bible study?",
    "What resources does The Chara Project offer?",
    "How do I understand the context of a Bible passage?",
    "What is the purpose of The Chara Project?",
    "How do I start a Bible study group?",
    "What should I know about Bible authors?",
    "How do I research the original language of Bible passages?",
    "What are the different literary styles in the Bible?"
  ]
}
```

---

## Endpoint Aliases

All API endpoints are available with or without the `/api` prefix:

| Short Form | API Form | Purpose |
|------------|----------|---------|
| `/query` | `/api/query` | Query the RAG system |
| `/status` | `/api/status` | System status |
| `/health` | `/api/health` | Health check |
| `/examples` | `/api/examples` | Example questions |

**Note**: Both forms work identically. Use whichever you prefer.

---

## Usage Examples

### Using cURL

**Query the system**:
```bash
curl -X POST http://localhost:8000/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is The Chara Project?", "n_results": 5}'
```

**Check health**:
```bash
curl http://localhost:8000/health
```

**Get system status**:
```bash
curl http://localhost:8000/status
```

**Get example questions**:
```bash
curl http://localhost:8000/examples
```

### Using Python

```python
import requests

# Query the RAG system
response = requests.post('http://localhost:8000/query', json={
    'question': 'What is The Chara Project?',
    'n_results': 5
})

result = response.json()
print(f"Answer: {result['answer']}")
print(f"Confidence: {result['confidence']}")
print(f"Sources: {len(result['sources'])}")

# Check health
health = requests.get('http://localhost:8000/health').json()
print(f"Status: {health['status']}")
```

### Using JavaScript (Fetch API)

```javascript
// Query the RAG system
fetch('http://localhost:8000/query', {
    method: 'POST',
    headers: {
        'Content-Type': 'application/json',
    },
    body: JSON.stringify({
        question: 'What is The Chara Project?',
        n_results: 5
    })
})
.then(response => response.json())
.then(data => {
    console.log('Answer:', data.answer);
    console.log('Confidence:', data.confidence);
    console.log('Sources:', data.sources.length);
});

// Check health
fetch('http://localhost:8000/health')
    .then(response => response.json())
    .then(data => console.log('Status:', data.status));
```

---

## Error Responses

### 404 Not Found
Endpoint does not exist.

```json
{
  "detail": "Not Found"
}
```

### 500 Internal Server Error
Error processing the request.

```json
{
  "detail": "Error processing query: ..."
}
```

### 503 Service Unavailable
RAG engine not initialized.

```json
{
  "detail": "RAG engine not initialized"
}
```

---

## Docker Health Check

The Docker health check uses the `/health` endpoint:

```dockerfile
HEALTHCHECK --interval=30s --timeout=10s --start-period=40s --retries=3 \
    CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')"
```

---

## CORS Configuration

CORS is not currently enabled. If you need to access the API from a different domain, you'll need to add CORS middleware:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

---

**Last Updated**: 2025-01-29  
**API Version**: 1.0.0
