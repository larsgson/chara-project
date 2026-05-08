#!/usr/bin/env python3
"""
Web Interface for The Chara Project RAG System
FastAPI-based web interface for querying the RAG system
"""

print("="*60)
print("LOADING: web_interface.py module")
print("="*60)

import os
import json
from typing import Optional, List
from datetime import datetime
from dotenv import load_dotenv

from fastapi import FastAPI, Request, Form, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse
# from fastapi.staticfiles import StaticFiles
# from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

from rag_engine import CharaRAGEngine, RAGResponse

# Load environment variables from .env file
load_dotenv()

# Pydantic models for API
class QueryRequest(BaseModel):
    question: str
    n_results: Optional[int] = 5


class QueryResponse(BaseModel):
    query: str
    answer: str
    sources: List[dict]
    confidence: float
    generated_at: str


# Initialize FastAPI app
app = FastAPI(
    title="The Chara Project RAG System",
    description="AI-powered question answering system for The Chara Project Bible study resources",
    version="1.0.0"
)

# Global RAG engine instance
rag_engine = None

# Templates for HTML rendering (not used - we use inline HTML_TEMPLATE instead)
# templates = Jinja2Templates(directory="templates")


# Startup event to initialize RAG engine
@app.on_event("startup")
async def startup_event():
    global rag_engine

    print("="*60)
    print("STARTUP: Initializing The Chara Project RAG Engine...")
    print("="*60)
    
    try:
        # Check if vector database exists, if not, build it
        if not os.path.exists("./chara_vector_db") or not os.path.exists("./chara_vector_db/chroma.sqlite3"):
            print("STARTUP: Vector database not found. Building it now...")
            
            # Check if we have the content file
            if not os.path.exists("./chara_content.json"):
                print("STARTUP ERROR: chara_content.json not found. Cannot build vector database.")
                print("STARTUP: App will start but RAG features will be disabled.")
                rag_engine = None
                return
            
            try:
                # Import and run vector_db builder
                import subprocess
                import sys
                
                print("STARTUP: Running vector_db.py to build database...")
                result = subprocess.run(
                    [sys.executable, "vector_db.py"],
                    capture_output=True,
                    text=True,
                    timeout=300  # 5 minute timeout
                )
                
                if result.returncode == 0:
                    print("STARTUP: Vector database built successfully!")
                    print(result.stdout)
                else:
                    print(f"STARTUP ERROR: Failed to build vector database")
                    print(f"STDERR: {result.stderr}")
                    print(f"STDOUT: {result.stdout}")
                    print("STARTUP: App will start but RAG features will be disabled.")
                    rag_engine = None
                    return
                    
            except Exception as e:
                print(f"STARTUP ERROR: Exception while building vector database: {str(e)}")
                import traceback
                traceback.print_exc()
                print("STARTUP: App will start but RAG features will be disabled.")
                rag_engine = None
                return

        # Try to use OpenAI if API key is available
        use_openai = bool(os.getenv("OPENAI_API_KEY"))
        print(f"STARTUP: OpenAI API key available: {use_openai}")

        print("STARTUP: Initializing RAG Engine...")
        rag_engine = CharaRAGEngine(use_openai=use_openai)
        print("STARTUP: RAG Engine initialized successfully!")

        # Print system info
        info = rag_engine.get_system_info()
        print(f"STARTUP: Vector DB has {info['vector_db_stats']['total_chunks']} chunks available")
        print(f"STARTUP: Generation method: {info['generation_method']}")
        print("="*60)
        print("STARTUP COMPLETE: Application ready to serve requests!")
        print("="*60)

    except Exception as e:
        print(f"STARTUP ERROR: Failed to initialize RAG engine: {str(e)}")
        import traceback
        traceback.print_exc()
        print("STARTUP: App will start but RAG features will be disabled.")
        rag_engine = None


# HTML template for the main interface
HTML_TEMPLATE = '''
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>The Chara Project - Bible Study RAG</title>
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            line-height: 1.6;
            color: #333;
            background-color: #f8f9fa;
        }

        .container {
            max-width: 1200px;
            margin: 0 auto;
            padding: 20px;
        }

        .header {
            background: linear-gradient(135deg, #2c3e50, #3498db);
            color: white;
            text-align: center;
            padding: 2rem;
            border-radius: 10px;
            margin-bottom: 30px;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);
        }

        .header h1 {
            font-size: 2.5rem;
            margin-bottom: 0.5rem;
        }

        .header p {
            font-size: 1.1rem;
            opacity: 0.9;
        }

        .search-section {
            background: white;
            padding: 2rem;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .search-form {
            display: flex;
            flex-direction: column;
            gap: 15px;
        }

        .search-input {
            padding: 15px;
            border: 2px solid #ddd;
            border-radius: 8px;
            font-size: 16px;
            transition: border-color 0.3s;
        }

        .search-input:focus {
            outline: none;
            border-color: #3498db;
        }

        .search-button {
            background: linear-gradient(135deg, #3498db, #2980b9);
            color: white;
            border: none;
            padding: 15px 30px;
            font-size: 16px;
            border-radius: 8px;
            cursor: pointer;
            transition: transform 0.2s;
        }

        .search-button:hover {
            transform: translateY(-2px);
            box-shadow: 0 4px 15px rgba(52, 152, 219, 0.3);
        }

        .search-button:disabled {
            background: #95a5a6;
            cursor: not-allowed;
            transform: none;
        }

        .results-section {
            background: white;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            overflow: hidden;
            display: none;
        }

        .result-header {
            background: #f8f9fa;
            padding: 20px;
            border-bottom: 1px solid #eee;
        }

        .result-query {
            font-size: 1.2rem;
            color: #2c3e50;
            margin-bottom: 10px;
        }

        .confidence-bar {
            background: #ecf0f1;
            height: 8px;
            border-radius: 4px;
            overflow: hidden;
        }

        .confidence-fill {
            height: 100%;
            background: linear-gradient(90deg, #e74c3c, #f39c12, #27ae60);
            transition: width 0.5s ease;
        }

        .answer-section {
            padding: 25px;
        }

        .answer-text {
            font-size: 1.1rem;
            line-height: 1.7;
            white-space: pre-wrap;
        }

        .sources-section {
            background: #f8f9fa;
            padding: 20px;
            border-top: 1px solid #eee;
        }

        .sources-header {
            font-size: 1.1rem;
            font-weight: 600;
            color: #2c3e50;
            margin-bottom: 15px;
        }

        .source-item {
            background: white;
            border: 1px solid #ddd;
            border-radius: 6px;
            padding: 15px;
            margin-bottom: 10px;
        }

        .source-title {
            font-weight: 600;
            color: #2980b9;
            margin-bottom: 5px;
        }

        .source-url {
            font-size: 0.9rem;
            color: #7f8c8d;
            margin-bottom: 8px;
        }

        .source-preview {
            font-size: 0.95rem;
            line-height: 1.5;
            color: #555;
        }

        .loading {
            display: none;
            text-align: center;
            padding: 20px;
        }

        .spinner {
            border: 4px solid #f3f3f3;
            border-top: 4px solid #3498db;
            border-radius: 50%;
            width: 40px;
            height: 40px;
            animation: spin 1s linear infinite;
            margin: 0 auto 10px;
        }

        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }

        .examples {
            background: white;
            padding: 2rem;
            border-radius: 10px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            margin-bottom: 30px;
        }

        .examples h3 {
            color: #2c3e50;
            margin-bottom: 15px;
        }

        .example-questions {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 10px;
        }

        .example-question {
            background: #f8f9fa;
            border: 1px solid #ddd;
            border-radius: 6px;
            padding: 12px;
            cursor: pointer;
            transition: background-color 0.3s;
        }

        .example-question:hover {
            background: #e9ecef;
            border-color: #3498db;
        }

        .footer {
            text-align: center;
            margin-top: 40px;
            padding: 20px;
            color: #7f8c8d;
        }

        @media (max-width: 768px) {
            .container {
                padding: 10px;
            }

            .header h1 {
                font-size: 2rem;
            }

            .search-section,
            .examples {
                padding: 1.5rem;
            }

            .example-questions {
                grid-template-columns: 1fr;
            }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>The Chara Project RAG</h1>
            <p>AI-powered Bible study assistance based on The Chara Project's resources</p>
        </div>

        <div class="examples">
            <h3>Try asking questions like:</h3>
            <div class="example-questions">
                <div class="example-question" onclick="setQuestion('What is the CHARA method for Bible study?')">
                    What is the CHARA method for Bible study?
                </div>
                <div class="example-question" onclick="setQuestion('How do I choose a Bible translation?')">
                    How do I choose a Bible translation?
                </div>
                <div class="example-question" onclick="setQuestion('How can I engage my neighbor in Bible study?')">
                    How can I engage my neighbor in Bible study?
                </div>
                <div class="example-question" onclick="setQuestion('How do I understand the context of a Bible passage?')">
                    How do I understand the context of a Bible passage?
                </div>
                <div class="example-question" onclick="setQuestion('What resources does The Chara Project offer?')">
                    What resources does The Chara Project offer?
                </div>
                <div class="example-question" onclick="setQuestion('How do I start a Bible study group?')">
                    How do I start a Bible study group?
                </div>
            </div>
        </div>

        <div class="search-section">
            <form class="search-form" onsubmit="submitQuery(event)">
                <textarea
                    class="search-input"
                    id="questionInput"
                    placeholder="Ask a question about Bible study methods, The Chara Project's resources, or how to engage others in Bible study..."
                    rows="3"
                    required
                ></textarea>
                <button type="submit" class="search-button" id="searchButton">
                    Ask Question
                </button>
            </form>
        </div>

        <div class="loading" id="loadingSection">
            <div class="spinner"></div>
            <p>Searching The Chara Project resources...</p>
        </div>

        <div class="results-section" id="resultsSection">
            <div class="result-header">
                <div class="result-query" id="resultQuery"></div>
                <div class="confidence-bar">
                    <div class="confidence-fill" id="confidenceFill"></div>
                </div>
                <small id="confidenceText"></small>
            </div>

            <div class="answer-section">
                <div class="answer-text" id="answerText"></div>
            </div>

            <div class="sources-section" id="sourcesSection">
                <div class="sources-header">Sources from The Chara Project:</div>
                <div id="sourcesList"></div>
            </div>
        </div>

        <div class="footer">
            <p>Powered by The Chara Project's Bible study resources | Visit <a href="https://www.thecharaproject.com" target="_blank">thecharaproject.com</a></p>
        </div>
    </div>

    <script>
        function setQuestion(question) {
            document.getElementById('questionInput').value = question;
            document.getElementById('questionInput').focus();
        }

        async function submitQuery(event) {
            event.preventDefault();

            const question = document.getElementById('questionInput').value.trim();
            if (!question) return;

            // Show loading, hide results
            document.getElementById('loadingSection').style.display = 'block';
            document.getElementById('resultsSection').style.display = 'none';
            document.getElementById('searchButton').disabled = true;

            try {
                const response = await fetch('/api/query', {
                    method: 'POST',
                    headers: {
                        'Content-Type': 'application/json',
                    },
                    body: JSON.stringify({
                        question: question,
                        n_results: 5
                    })
                });

                if (!response.ok) {
                    throw new Error(`HTTP error! status: ${response.status}`);
                }

                const data = await response.json();
                displayResults(data);

            } catch (error) {
                console.error('Error:', error);
                alert('Sorry, there was an error processing your question. Please try again.');
            } finally {
                document.getElementById('loadingSection').style.display = 'none';
                document.getElementById('searchButton').disabled = false;
            }
        }

        function displayResults(data) {
            // Display query
            document.getElementById('resultQuery').textContent = `"${data.query}"`;

            // Display confidence
            const confidence = Math.round(data.confidence * 100);
            document.getElementById('confidenceFill').style.width = `${confidence}%`;
            document.getElementById('confidenceText').textContent = `Confidence: ${confidence}%`;

            // Display answer
            document.getElementById('answerText').textContent = data.answer;

            // Display sources
            const sourcesList = document.getElementById('sourcesList');
            sourcesList.innerHTML = '';

            if (data.sources && data.sources.length > 0) {
                data.sources.forEach((source, index) => {
                    const sourceItem = document.createElement('div');
                    sourceItem.className = 'source-item';

                    const similarity = Math.round((source.similarity_score || 0) * 100);

                    sourceItem.innerHTML = `
                        <div class="source-title">${source.title}</div>
                        <div class="source-url">
                            <a href="${source.url}" target="_blank">${source.url}</a>
                            (Relevance: ${similarity}%)
                        </div>
                        <div class="source-preview">${source.content_preview}</div>
                    `;

                    sourcesList.appendChild(sourceItem);
                });
            } else {
                sourcesList.innerHTML = '<p>No specific sources found.</p>';
            }

            // Show results
            document.getElementById('resultsSection').style.display = 'block';
            document.getElementById('resultsSection').scrollIntoView({ behavior: 'smooth' });
        }

        // Auto-resize textarea
        document.getElementById('questionInput').addEventListener('input', function() {
            this.style.height = 'auto';
            this.style.height = Math.min(this.scrollHeight, 150) + 'px';
        });
    </script>
</body>
</html>
'''


# Routes
@app.get("/", response_class=HTMLResponse)
async def home():
    """Serve the main HTML interface"""
    return HTMLResponse(content=HTML_TEMPLATE)


# Query endpoints
@app.post("/query")
@app.post("/api/query")
async def query_api(request: QueryRequest):
    """API endpoint for querying the RAG system"""
    global rag_engine

    if not rag_engine:
        raise HTTPException(status_code=503, detail="RAG engine not initialized")

    try:
        response = rag_engine.query(request.question, n_results=request.n_results)

        return QueryResponse(
            query=response.query,
            answer=response.answer,
            sources=response.sources,
            confidence=response.confidence,
            generated_at=response.generated_at.isoformat()
        )

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing query: {str(e)}")






@app.get("/status")
@app.get("/api/status")
async def status():
    """Get system status"""
    global rag_engine

    if not rag_engine:
        return {"status": "RAG engine not initialized"}

    try:
        info = rag_engine.get_system_info()
        return {
            "status": "operational",
            "system_info": info
        }
    except Exception as e:
        return {"status": "error", "error": str(e)}


@app.get("/api/health")
async def api_health():
    """Health check endpoint"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/health")
async def health():
    """Health check endpoint (alias for /api/health for Docker health checks)"""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# Additional utility endpoints
@app.get("/examples")
@app.get("/api/examples")
async def get_examples():
    """Get example questions"""
    examples = [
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

    return {"examples": examples}


if __name__ == "__main__":
    import uvicorn

    print("Starting The Chara Project RAG Web Interface...")
    print("Make sure you have:")
    print("1. Run chara_scraper.py to scrape content")
    print("2. Run vector_db.py to create embeddings")
    print("3. Set OPENAI_API_KEY environment variable (optional)")
    print()

    # Use PORT environment variable for cloud deployments (Digital Ocean, Railway, Render, etc.)
    port = int(os.getenv("PORT", 8000))
    host = os.getenv("HOST", "0.0.0.0")

    uvicorn.run(
        app,
        host=host,
        port=port,
        log_level="info"
    )
