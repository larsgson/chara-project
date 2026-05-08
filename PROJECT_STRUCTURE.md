# Project Structure - The Chara RAG Project

This document provides an overview of the project organization and explains the purpose of each file and directory.

## Overview

The Chara RAG Project is a Retrieval-Augmented Generation (RAG) system for Bible study resources. The architecture consists of:

1. **Web Scraping Layer**: Extracts content from The Chara Project website
2. **Vector Database Layer**: Stores and retrieves semantically similar content
3. **RAG Engine Layer**: Combines retrieval with LLM generation
4. **Web Interface Layer**: Provides user-facing API and UI

## Directory Structure

```
chara-project/
├── Core RAG System
│   ├── rag_engine.py           # Main RAG engine with LLM integration
│   ├── vector_db.py            # Vector database manager (ChromaDB)
│   ├── chara_scraper.py        # Web scraper for content extraction
│   └── chara_vector_db/        # Vector database storage (generated)
│
├── Web Interface
│   ├── web_interface.py        # FastAPI application with embedded HTML
│   └── start_web.py            # Web server startup script
│
├── Setup and Maintenance
│   ├── setup_rag.py            # Initial setup wizard
│   ├── update_content.py       # Content refresh utility
│   ├── create_content.py       # Content creation helpers
│   └── fetch_scraper.py        # Scraper utilities
│
├── Testing and Demo
│   ├── demo.py                 # Command-line demo
│   └── test_rag_simple.py      # Basic test suite
│
├── Data Files
│   ├── chara_content.json      # Cached scraped content
│   └── chara_vector_db/        # Vector database files
│
├── Configuration
│   ├── .env                    # Environment variables (not in git)
│   ├── .env.example            # Environment template
│   ├── requirements.txt        # Python dependencies
│   └── .python-version         # Python version specification
│
├── Docker
│   ├── Dockerfile              # Container build configuration
│   ├── docker-compose.yml      # Docker Compose orchestration
│   └── .dockerignore           # Files excluded from Docker build
│
├── Documentation
│   ├── README.md               # Main project documentation
│   ├── DEPLOYMENT.md           # Deployment guide
│   ├── CHANGELOG.md            # Version history and changes
│   ├── PROJECT_STRUCTURE.md    # This file
│   └── LICENSE                 # MIT License
│
└── Git Configuration
    └── .gitignore              # Git exclusions
```

## Core Files Explained

### RAG System Components

#### `rag_engine.py`
**Purpose**: Core RAG engine that combines vector search with LLM generation.

**Key Classes**:
- `RAGResponse`: Data structure for RAG responses
- `CharaRAGEngine`: Main RAG engine class

**Key Methods**:
- `query()`: Process questions and generate answers
- `_retrieve_context()`: Semantic search in vector database
- `_generate_answer()`: LLM-based answer generation
- `_generate_template_answer()`: Fallback template-based answers

**Dependencies**: OpenAI API (optional), vector_db, chara_scraper

#### `vector_db.py`
**Purpose**: Manages the ChromaDB vector database for semantic search.

**Key Classes**:
- `VectorDBManager`: Database operations wrapper

**Key Methods**:
- `add_documents()`: Add content to database
- `query()`: Semantic search
- `get_stats()`: Database statistics
- `clear()`: Reset database

**Technologies**: ChromaDB, sentence-transformers (all-MiniLM-L6-v2)

#### `chara_scraper.py`
**Purpose**: Web scraping functionality for The Chara Project website.

**Key Classes**:
- `PageContent`: Data structure for scraped pages
- `CharaProjectScraper`: Main scraper class

**Key Methods**:
- `scrape_all()`: Full site scraping
- `scrape_page()`: Single page extraction
- `save_to_json()`: Content persistence
- `load_from_json()`: Content loading

**Technologies**: requests, BeautifulSoup4, Selenium (optional)

### Web Interface

#### `web_interface.py`
**Purpose**: FastAPI web application with REST API and HTML interface.

**Components**:
- Pydantic models (`QueryRequest`, `QueryResponse`)
- FastAPI app with routes
- Embedded HTML template (single-page app)
- Startup event handler for RAG initialization

**Endpoints**:
- `GET /` - Main web interface
- `POST /query` - RAG query endpoint
- `GET /status` - System status
- `GET /health` - Health check
- `GET /examples` - Example questions

**Port**: 8000 (configurable via environment)

#### `start_web.py`
**Purpose**: Simple startup script that launches the FastAPI app.

**Features**:
- Environment validation
- Dependency checking
- User-friendly status messages
- Uvicorn server configuration

### Setup and Maintenance

#### `setup_rag.py`
**Purpose**: Complete setup wizard for first-time installation.

**Workflow**:
1. Check dependencies
2. Configure environment variables
3. Scrape website content
4. Build vector database
5. Test the system
6. Create startup scripts (optional)

**Usage**: `python setup_rag.py`

#### `update_content.py`
**Purpose**: Refresh content from The Chara Project website.

**Features**:
- Incremental updates
- Preserves existing data
- Rebuilds vector database
- Progress reporting

**Usage**: `python update_content.py`

### Testing and Demo

#### `demo.py`
**Purpose**: Interactive command-line demonstration.

**Features**:
- System status check
- Interactive Q&A loop
- Example questions
- Statistics display

**Usage**: `python demo.py`

#### `test_rag_simple.py`
**Purpose**: Basic test suite for RAG functionality.

**Tests**:
- Vector database operations
- Query processing
- Answer generation
- Source retrieval

**Usage**: `python test_rag_simple.py`

## Data Files

### `chara_content.json`
**Format**: JSON array of page objects

**Structure**:
```json
[
  {
    "url": "https://example.com/page1",
    "title": "Page Title",
    "content": "Full text content...",
    "metadata": {
      "scraped_at": "2025-01-29T10:00:00",
      "word_count": 1500
    }
  }
]
```

**Generated by**: `chara_scraper.py` during setup or update

### `chara_vector_db/`
**Format**: ChromaDB persistent storage

**Contents**:
- Embeddings (vector representations of text chunks)
- Metadata (source URLs, titles, timestamps)
- Index files for fast similarity search

**Size**: Typically 50-200MB depending on content volume

**Generated by**: `setup_rag.py` or `update_content.py`

## Configuration Files

### `.env` (Not in Git)
**Purpose**: Environment-specific configuration

**Required Variables**:
```bash
PORT=8000                          # Web server port
HOST=127.0.0.1                     # Bind address
OPENAI_API_KEY=sk-...              # Optional OpenAI key
```

### `requirements.txt`
**Purpose**: Python dependencies

**Key Dependencies**:
- `fastapi`, `uvicorn` - Web framework
- `chromadb` - Vector database
- `sentence-transformers` - Embeddings
- `openai` - LLM integration
- `beautifulsoup4` - Web scraping
- `pandas`, `numpy` - Data processing

## Docker Files

### `Dockerfile`
**Purpose**: Container image build instructions

**Stages**:
1. Base image: `python:3.11-slim`
2. System dependencies: gcc, g++, curl
3. Python dependencies: requirements.txt
4. NLTK data downloads
5. Application code copy
6. Non-root user setup
7. Health check configuration

### `docker-compose.yml`
**Purpose**: Service orchestration

**Configuration**:
- Port mapping: 8000:8000
- Volume mounts: vector_db, content.json
- Resource limits: 2 CPUs, 4GB RAM
- Health checks: 30s interval
- Restart policy: unless-stopped

### `.dockerignore`
**Purpose**: Exclude files from Docker build

**Excluded**:
- Python cache files
- Virtual environments
- Git files
- Documentation
- Test files
- Development files

## Workflow Diagrams

### Initial Setup Flow

```
User runs: python setup_rag.py
    ↓
Check dependencies
    ↓
Configure environment (.env)
    ↓
Scrape website content → chara_content.json
    ↓
Build vector database → chara_vector_db/
    ↓
Test the system
    ↓
Ready to use!
```

### Query Processing Flow

```
User asks question (via web or API)
    ↓
web_interface.py receives POST /query
    ↓
rag_engine.py processes query
    ↓
vector_db.py searches for relevant content
    ↓
RAG engine retrieves top N results
    ↓
Generate answer using:
  - OpenAI GPT-3.5 (if API key available)
  - OR template-based generation (fallback)
    ↓
Return structured response with:
  - Generated answer
  - Source references
  - Confidence score
    ↓
Display in web interface
```

### Content Update Flow

```
User runs: python update_content.py
    ↓
Load existing content (if any)
    ↓
Scrape website for new/updated pages
    ↓
Merge with existing content
    ↓
Save to chara_content.json
    ↓
Rebuild vector database
    ↓
Content refreshed!
```

## File Sizes (Approximate)

| File/Directory | Size | Notes |
|----------------|------|-------|
| `chara_content.json` | 2-10 MB | Depends on website content |
| `chara_vector_db/` | 50-200 MB | Vector embeddings |
| `requirements.txt` | 2 KB | Dependency list |
| `web_interface.py` | 30-50 KB | Includes HTML template |
| `rag_engine.py` | 15-25 KB | Core logic |
| Docker image | 2-3 GB | With all dependencies |

## Port Usage

| Port | Service | Purpose |
|------|---------|---------|
| 8000 | FastAPI | Web interface (default) |
| 80 | Nginx | Reverse proxy (production) |
| 443 | Nginx | HTTPS (production) |

## Environment Variables Reference

| Variable | Default | Required | Purpose |
|----------|---------|----------|---------|
| `PORT` | 8000 | No | Web server port |
| `HOST` | 127.0.0.1 | No | Bind address |
| `OPENAI_API_KEY` | - | No | GPT-3.5 integration |

## Development vs Production

### Development Setup
- Host: `127.0.0.1` (localhost only)
- Port: `8000`
- Debug logging enabled
- Volume mounts for live reload
- No reverse proxy

### Production Setup
- Host: `0.0.0.0` (all interfaces)
- Port: `8000` (behind Nginx on 80/443)
- Production logging
- No volume mounts (baked into image)
- Nginx reverse proxy with SSL

## Maintenance Tasks

### Daily
- Monitor logs: `docker-compose logs -f`
- Check health: `curl http://localhost:8000/health`

### Weekly
- Review resource usage: `docker stats`
- Check disk space: `df -h`
- Review error logs

### Monthly
- Update content: `python update_content.py`
- Update dependencies: `pip install -r requirements.txt --upgrade`
- Backup vector database: `tar -czf backup.tar.gz chara_vector_db/`

### Quarterly
- Review and update documentation
- Performance testing and optimization
- Security updates

## Troubleshooting Quick Reference

### Issue: "Vector database not found"
**Solution**: Run `python setup_rag.py`

### Issue: "Port already in use"
**Solution**: Change `PORT` in `.env` or stop conflicting service

### Issue: "High memory usage"
**Solution**: Increase droplet size or reduce `n_results` in queries

### Issue: "OpenAI API errors"
**Solution**: Check API key or disable with `use_openai=False`

### Issue: "Slow startup"
**Solution**: Normal - vector database loads embeddings (30-60s)

## Additional Resources

- **Main Documentation**: [README.md](README.md)
- **Deployment Guide**: [DEPLOYMENT.md](DEPLOYMENT.md)
- **Change History**: [CHANGELOG.md](CHANGELOG.md)
- **License**: [LICENSE](LICENSE)

## Contributing

When adding new files to the project:
1. Update this document with file description
2. Add appropriate .gitignore entries
3. Update .dockerignore if needed
4. Document in README.md if user-facing
5. Update CHANGELOG.md with changes

---

**Last Updated**: 2025-01-29  
**Project Version**: 2.0.0  
**Maintainer**: larsgson