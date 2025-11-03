# The Chara Project RAG System

This is a Retrieval-Augmented Generation (RAG) system that provides AI-powered question answering based exclusively on content from The Chara Project website (thecharaproject.com).

## What is The Chara Project?

The Chara Project is a nonprofit organization focused on Bible study education. Their mission is to build confidence in studying the Bible on your own and with your neighbor, regardless of faith background. They developed the CHARA Bible Study Guide methodology:

- **C**ontext: Understanding the text surrounding the passage
- **H**istory: Understanding the history and culture of the ancient world
- **A**uthor: Understanding the author's purpose and writing style
- **R**esearch: Digging deeper through word and translation study
- **A**pply: Identifying how to apply the passage to your life

## System Components

1. **Web Scraper** (`chara_scraper.py`) - Scrapes content from thecharaproject.com
2. **Vector Database** (`vector_db.py`) - Creates embeddings and manages retrieval
3. **RAG Engine** (`rag_engine.py`) - Combines retrieval with text generation
4. **Web Interface** (`web_interface.py`) - Provides a user-friendly web interface

## Quick Start

### Option 1: Use the setup script (Recommended)
```bash
python setup_rag.py
```

### Option 2: Manual setup
1. Install dependencies: `pip install -r requirements.txt`
2. Run scraper: `python chara_scraper.py`
3. Create vector database: `python vector_db.py`
4. Test RAG engine: `python rag_engine.py`
5. Start web interface: `python web_interface.py`

## Starting the System

After setup, you can start the web interface:

- Linux/Mac: `./start_rag.sh`
- Windows: `start_rag.bat`
- Or directly: `python web_interface.py`

Then open http://localhost:8000 in your browser.

## Environment Variables

- `OPENAI_API_KEY` (optional): For better text generation using GPT-3.5
- Without OpenAI key, the system uses template-based generation

## Example Questions

Try asking questions like:
- "What is the CHARA method for Bible study?"
- "How do I choose a Bible translation?"
- "How can I engage my neighbor in Bible study?"
- "What resources does The Chara Project offer?"
- "How do I understand the context of a Bible passage?"

## Files Generated

- `chara_content.json` - Scraped website content
- `chara_vector_db/` - Vector database directory
- `start_rag.sh` / `start_rag.bat` - Startup scripts

## Content Scope

This RAG system is specifically limited to content from The Chara Project website. It will not answer questions outside of Bible study methodology and The Chara Project's resources.

## Support

For questions about The Chara Project itself, visit: https://www.thecharaproject.com

For technical issues with this RAG system, check the logs and error messages.
