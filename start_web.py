#!/usr/bin/env python3
"""
Simple startup script for The Chara Project RAG Web Interface
"""

import os
import sys
import uvicorn
from pathlib import Path
from dotenv import load_dotenv

def main():
    # Load environment variables from .env file
    load_dotenv()

    print("=" * 60)
    print("The Chara Project RAG System - Web Interface")
    print("=" * 60)

    # Check if we're in the right directory
    if not os.path.exists("chara_content.json"):
        print("❌ Error: chara_content.json not found")
        print("Please run this script from the chara-project directory")
        return

    if not os.path.exists("chara_vector_db"):
        print("❌ Error: Vector database not found")
        print("Please run the setup first: python setup_rag.py")
        return

    print("✅ Content file found")
    print("✅ Vector database found")

    # Check OpenAI key
    if os.getenv("OPENAI_API_KEY"):
        print("✅ OpenAI API key found - will use GPT-3.5")
    else:
        print("⚠️  No OpenAI API key - will use template generation")

    print("\nStarting web interface...")
    print("Once started, open your browser to:")
    print("🌐 http://localhost:8000")
    print("\nPress Ctrl+C to stop the server")
    print("-" * 60)

    try:
        # Import the FastAPI app
        from web_interface import app

        # Use PORT environment variable for cloud deployments (Digital Ocean, Railway, Render, etc.)
        port = int(os.getenv("PORT", 8000))
        # Use 0.0.0.0 for cloud, 127.0.0.1 for local (override with HOST env var)
        host = os.getenv("HOST", "127.0.0.1")

        # Start the server
        uvicorn.run(
            app,
            host=host,
            port=port,
            log_level="info",
            access_log=True
        )

    except KeyboardInterrupt:
        print("\n\n✅ Web interface stopped by user")
    except ImportError as e:
        print(f"❌ Import error: {e}")
        print("Make sure all dependencies are installed")
    except Exception as e:
        print(f"❌ Error starting web interface: {e}")
        print("Check the logs above for more details")

if __name__ == "__main__":
    main()
