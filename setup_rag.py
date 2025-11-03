#!/usr/bin/env python3
"""
Setup script for The Chara Project RAG System
Orchestrates the complete setup process from scraping to running the web interface
"""

import os
import sys
import json
import subprocess
import time
from datetime import datetime
from typing import Optional
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

def print_section(title: str):
    """Print a formatted section header"""
    print("\n" + "="*60)
    print(f" {title}")
    print("="*60)

def print_step(step: str):
    """Print a step with formatting"""
    print(f"\n🔹 {step}")

def print_success(message: str):
    """Print success message"""
    print(f"✅ {message}")

def print_error(message: str):
    """Print error message"""
    print(f"❌ {message}")

def print_warning(message: str):
    """Print warning message"""
    print(f"⚠️  {message}")

def check_dependencies():
    """Check if required dependencies are installed"""
    print_section("Checking Dependencies")

    # Map package names to their Python module names
    package_modules = {
        'requests': 'requests',
        'beautifulsoup4': 'bs4',
        'chromadb': 'chromadb',
        'sentence_transformers': 'sentence_transformers',
        'fastapi': 'fastapi',
        'uvicorn': 'uvicorn',
        'pandas': 'pandas',
        'numpy': 'numpy',
        'tqdm': 'tqdm'
    }

    missing_packages = []

    for package, module in package_modules.items():
        try:
            __import__(module)
            print_success(f"{package} is installed")
        except ImportError:
            missing_packages.append(package)
            print_error(f"{package} is missing")

    if missing_packages:
        print_warning("Some dependencies are missing!")
        print("Please install them with:")
        print(f"pip install {' '.join(missing_packages)}")

        choice = input("\nWould you like to install them automatically? (y/N): ")
        if choice.lower() == 'y':
            print_step("Installing missing packages...")
            try:
                subprocess.check_call([sys.executable, '-m', 'pip', 'install'] + missing_packages)
                print_success("All dependencies installed successfully!")
            except subprocess.CalledProcessError:
                print_error("Failed to install dependencies automatically")
                print("Please install them manually and run this script again")
                return False
        else:
            print("Please install the missing dependencies and run this script again")
            return False

    return True

def setup_environment():
    """Setup environment variables and configuration"""
    print_section("Environment Setup")

    # Check for OpenAI API key
    openai_key = os.getenv("OPENAI_API_KEY")
    if openai_key:
        print_success("OpenAI API key found - will use GPT for generation")
    else:
        print_warning("No OpenAI API key found")
        print("The system will work with template-based generation")
        print("For better results, set OPENAI_API_KEY environment variable")

        choice = input("Would you like to enter your OpenAI API key now? (y/N): ")
        if choice.lower() == 'y':
            key = input("Enter your OpenAI API key: ").strip()
            if key:
                os.environ["OPENAI_API_KEY"] = key
                print_success("OpenAI API key set for this session")
            else:
                print("No key entered, continuing with template-based generation")

    # Create necessary directories
    print_step("Creating directories...")
    os.makedirs("data", exist_ok=True)
    os.makedirs("logs", exist_ok=True)
    print_success("Directories created")
    
    return True

def run_scraper():
    """Run the web scraper to collect content"""
    print_section("Web Scraping")

    # Check if content already exists
    if os.path.exists("chara_content.json"):
        print_warning("Scraped content already exists")

        # Check age of content
        mtime = os.path.getmtime("chara_content.json")
        age_days = (time.time() - mtime) / 86400

        print(f"Content is {age_days:.1f} days old")

        if age_days > 7:
            print("Content is more than 7 days old")
            choice = input("Would you like to re-scrape? (y/N): ")
        else:
            choice = input("Would you like to re-scrape? (y/N): ")

        if choice.lower() != 'y':
            print("Using existing scraped content")
            return True

    print_step("Starting web scraper...")
    try:
        from chara_scraper import CharaProjectScraper

        scraper = CharaProjectScraper()
        print("Scraping The Chara Project website...")
        print("This may take a few minutes...")

        content = scraper.crawl_site(max_pages=50)
        scraper.save_content("chara_content.json")

        print_success(f"Successfully scraped {len(content)} pages")

        # Print summary
        total_chars = sum(len(page.content) for page in content)
        print(f"Total content: {total_chars:,} characters")

        return True

    except Exception as e:
        print_error(f"Error during scraping: {str(e)}")
        return False

def create_vector_database():
    """Create vector embeddings database"""
    print_section("Vector Database Creation")

    # Check if vector DB already exists
    if os.path.exists("chara_vector_db"):
        print_warning("Vector database already exists")
        choice = input("Would you like to rebuild it? (y/N): ")
        if choice.lower() != 'y':
            print("Using existing vector database")
            return True

    # Check if scraped content exists
    if not os.path.exists("chara_content.json"):
        print_error("No scraped content found. Please run scraper first.")
        return False

    print_step("Loading scraped content...")
    try:
        with open("chara_content.json", 'r', encoding='utf-8') as f:
            data = json.load(f)

        print_success(f"Loaded {len(data)} pages")

    except Exception as e:
        print_error(f"Error loading content: {str(e)}")
        return False

    print_step("Creating vector embeddings...")
    print("This process will:")
    print("- Download the embedding model (first time only)")
    print("- Create text chunks from scraped content")
    print("- Generate embeddings for all chunks")
    print("- Store in ChromaDB vector database")
    print("\nThis may take several minutes...")

    try:
        from vector_db import VectorDBManager
        from chara_scraper import PageContent

        # Initialize vector database
        vector_db = VectorDBManager()

        # Convert data to PageContent objects
        pages = []
        for item in data:
            page = PageContent(
                url=item['url'],
                title=item['title'],
                content=item['content'],
                metadata=item['metadata'],
                scraped_at=datetime.fromisoformat(item['scraped_at'])
            )
            pages.append(page)

        # Clear existing collection if rebuilding
        if os.path.exists("chara_vector_db"):
            vector_db.clear_collection()

        # Add content to vector database
        vector_db.add_content(pages, chunk_size=500)

        # Get stats
        stats = vector_db.get_collection_stats()
        print_success(f"Vector database created with {stats['total_chunks']} chunks")

        return True

    except Exception as e:
        print_error(f"Error creating vector database: {str(e)}")
        return False

def test_rag_system():
    """Test the RAG system with sample queries"""
    print_section("Testing RAG System")

    try:
        from rag_engine import CharaRAGEngine

        print_step("Initializing RAG engine...")
        use_openai = bool(os.getenv("OPENAI_API_KEY"))
        rag_engine = CharaRAGEngine(use_openai=use_openai)

        # Get system info
        info = rag_engine.get_system_info()
        print_success("RAG engine initialized successfully")
        print(f"Vector DB chunks: {info['vector_db_stats']['total_chunks']}")
        print(f"Generation method: {info['generation_method']}")

        # Test with sample queries
        test_queries = [
            "What is the CHARA method?",
            "How do I choose a Bible translation?",
            "How can I engage my neighbor in Bible study?"
        ]

        print_step("Running test queries...")
        for i, query in enumerate(test_queries, 1):
            print(f"\nTest {i}: {query}")

            response = rag_engine.query(query)

            print(f"Confidence: {response.confidence:.2f}")
            print(f"Sources found: {len(response.sources)}")
            print(f"Answer preview: {response.answer[:100]}...")

        print_success("All tests completed successfully!")
        return True

    except Exception as e:
        print_error(f"Error testing RAG system: {str(e)}")
        return False

def create_startup_script():
    """Create a startup script for easy launching"""
    print_section("Creating Startup Script")

    startup_script = '''#!/bin/bash
# The Chara Project RAG System Startup Script

echo "Starting The Chara Project RAG System..."

# Check if virtual environment exists
if [ -d "venv" ]; then
    echo "Activating virtual environment..."
    source venv/bin/activate
fi

# Set environment variables if .env file exists
if [ -f ".env" ]; then
    echo "Loading environment variables..."
    export $(cat .env | xargs)
fi

echo "Starting web interface..."
python web_interface.py
'''

    try:
        with open("start_rag.sh", "w") as f:
            f.write(startup_script)

        # Make executable on Unix systems
        if os.name != 'nt':
            os.chmod("start_rag.sh", 0o755)

        print_success("Created start_rag.sh script")

        # Create Windows batch file too
        windows_script = '''@echo off
echo Starting The Chara Project RAG System...

REM Check if virtual environment exists
if exist "venv\\Scripts\\activate.bat" (
    echo Activating virtual environment...
    call venv\\Scripts\\activate.bat
)

REM Set environment variables if .env file exists
if exist ".env" (
    echo Loading environment variables...
    for /f "tokens=*" %%i in (.env) do set %%i
)

echo Starting web interface...
python web_interface.py

pause
'''

        with open("start_rag.bat", "w") as f:
            f.write(windows_script)

        print_success("Created start_rag.bat script")

        return True

    except Exception as e:
        print_error(f"Error creating startup script: {str(e)}")
        return False

def create_readme():
    """Create README file with usage instructions"""
    print_section("Creating Documentation")

    readme_content = '''# The Chara Project RAG System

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
'''

    try:
        with open("README.md", "w") as f:
            f.write(readme_content)

        print_success("Created README.md")
        return True

    except Exception as e:
        print_error(f"Error creating README: {str(e)}")
        return False

def main():
    """Main setup orchestration"""
    print_section("The Chara Project RAG System Setup")
    print("This script will set up a complete RAG system based on The Chara Project's website content.")
    print("\nThe system will:")
    print("1. Check dependencies")
    print("2. Set up environment")
    print("3. Scrape The Chara Project website")
    print("4. Create vector embeddings database")
    print("5. Test the RAG system")
    print("6. Create startup scripts")
    print("7. Generate documentation")

    choice = input("\nProceed with setup? (Y/n): ")
    if choice.lower() == 'n':
        print("Setup cancelled.")
        return

    # Track setup progress
    steps = [
        ("Check Dependencies", check_dependencies),
        ("Setup Environment", setup_environment),
        ("Run Web Scraper", run_scraper),
        ("Create Vector Database", create_vector_database),
        ("Test RAG System", test_rag_system),
        ("Create Startup Scripts", create_startup_script),
        ("Create Documentation", create_readme)
    ]

    completed_steps = 0

    for step_name, step_func in steps:
        print_step(f"Step {completed_steps + 1}/{len(steps)}: {step_name}")

        if step_func():
            completed_steps += 1
            print_success(f"Completed: {step_name}")
        else:
            print_error(f"Failed: {step_name}")
            print("Setup cannot continue. Please fix the error and try again.")
            return

    # Final summary
    print_section("Setup Complete!")
    print_success("All steps completed successfully!")
    print("\n🎉 The Chara Project RAG system is ready to use!")
    print("\nNext steps:")
    print("1. Start the web interface:")
    print("   - Linux/Mac: ./start_rag.sh")
    print("   - Windows: start_rag.bat")
    print("   - Or: python web_interface.py")
    print("\n2. Open http://localhost:8000 in your browser")
    print("\n3. Start asking questions about Bible study methods and The Chara Project's resources!")

    # Offer to start immediately
    choice = input("\nWould you like to start the web interface now? (y/N): ")
    if choice.lower() == 'y':
        print_step("Starting web interface...")
        try:
            import subprocess
            subprocess.run([sys.executable, "web_interface.py"])
        except KeyboardInterrupt:
            print("\nWeb interface stopped.")
        except Exception as e:
            print_error(f"Error starting web interface: {str(e)}")
            print("You can start it manually with: python web_interface.py")

if __name__ == "__main__":
    main()
