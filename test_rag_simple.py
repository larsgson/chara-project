#!/usr/bin/env python3
"""
Simple test script for The Chara Project RAG System
Verifies that all components are working correctly with fresh content
"""

import os
import json
from datetime import datetime

def test_content_exists():
    """Test that scraped content exists and is valid"""
    print("Testing scraped content...")

    if not os.path.exists("chara_content.json"):
        print("❌ chara_content.json not found")
        return False

    try:
        with open("chara_content.json", 'r', encoding='utf-8') as f:
            data = json.load(f)

        print(f"✅ Found {len(data)} pages of content")

        # Check content quality
        total_chars = sum(len(page['content']) for page in data)
        print(f"✅ Total content: {total_chars:,} characters")

        # List the pages
        print("Pages found:")
        for page in data:
            print(f"  - {page['title']} ({len(page['content'])} chars)")

        return True

    except Exception as e:
        print(f"❌ Error loading content: {e}")
        return False

def test_vector_database():
    """Test vector database functionality"""
    print("\nTesting vector database...")

    if not os.path.exists("chara_vector_db"):
        print("❌ Vector database directory not found")
        return False

    try:
        from vector_db import VectorDBManager

        vector_db = VectorDBManager()
        stats = vector_db.get_collection_stats()

        print(f"✅ Vector database loaded")
        print(f"✅ Chunks in database: {stats['total_chunks']}")
        print(f"✅ Embedding model: {stats['embedding_model']}")

        # Test search
        results = vector_db.search("CHARA method", n_results=3)
        print(f"✅ Search test returned {len(results)} results")

        return True

    except Exception as e:
        print(f"❌ Error testing vector database: {e}")
        return False

def test_rag_engine():
    """Test RAG engine functionality"""
    print("\nTesting RAG engine...")

    try:
        from rag_engine import CharaRAGEngine

        # Initialize with or without OpenAI
        use_openai = bool(os.getenv("OPENAI_API_KEY"))
        print(f"Using OpenAI: {use_openai}")

        rag_engine = CharaRAGEngine(use_openai=use_openai)

        # Get system info
        info = rag_engine.get_system_info()
        print(f"✅ RAG engine initialized")
        print(f"✅ Generation method: {info['generation_method']}")
        print(f"✅ Vector DB chunks: {info['vector_db_stats']['total_chunks']}")

        # Test queries
        test_questions = [
            "What is CHARA?",
            "How do I study the Bible?",
            "What is The Chara Project?"
        ]

        for question in test_questions:
            print(f"\nTesting: {question}")
            response = rag_engine.query(question)
            print(f"  Confidence: {response.confidence:.2f}")
            print(f"  Sources: {len(response.sources)}")
            print(f"  Answer length: {len(response.answer)} chars")
            print(f"  Preview: {response.answer[:100]}...")

        print("✅ All RAG tests passed")
        return True

    except Exception as e:
        print(f"❌ Error testing RAG engine: {e}")
        return False

def test_web_interface():
    """Test web interface can be imported and initialized"""
    print("\nTesting web interface...")

    try:
        from web_interface import app
        print("✅ Web interface imports successfully")

        # Check if templates directory exists
        if os.path.exists("templates"):
            print("✅ Templates directory found")
        else:
            print("⚠️  Templates directory not found (web interface may not work)")

        return True

    except Exception as e:
        print(f"❌ Error testing web interface: {e}")
        return False

def print_summary():
    """Print system summary"""
    print("\n" + "="*60)
    print("SYSTEM SUMMARY")
    print("="*60)

    # Content info
    if os.path.exists("chara_content.json"):
        with open("chara_content.json", 'r', encoding='utf-8') as f:
            data = json.load(f)

        scraped_time = datetime.fromisoformat(data[0]['scraped_at'])
        time_ago = datetime.now() - scraped_time

        print(f"📄 Content: {len(data)} pages, scraped {time_ago.days} days ago")

    # Vector DB info
    if os.path.exists("chara_vector_db"):
        try:
            from vector_db import VectorDBManager
            vector_db = VectorDBManager()
            stats = vector_db.get_collection_stats()
            print(f"🔍 Vector DB: {stats['total_chunks']} chunks using {stats['embedding_model']}")
        except:
            print("🔍 Vector DB: Present but not accessible")

    # OpenAI status
    has_openai = bool(os.getenv("OPENAI_API_KEY"))
    print(f"🤖 Generation: {'OpenAI GPT-3.5' if has_openai else 'Template-based'}")

    print("\nTo start the web interface:")
    print("  python web_interface.py")
    print("\nThen open: http://localhost:8000")

def main():
    """Run all tests"""
    print("The Chara Project RAG System - Simple Test")
    print("="*50)

    tests = [
        ("Content", test_content_exists),
        ("Vector Database", test_vector_database),
        ("RAG Engine", test_rag_engine),
        ("Web Interface", test_web_interface)
    ]

    passed = 0
    failed = 0

    for test_name, test_func in tests:
        print(f"\n{'='*20} {test_name} {'='*20}")

        try:
            if test_func():
                passed += 1
            else:
                failed += 1
        except Exception as e:
            print(f"❌ Test failed with exception: {e}")
            failed += 1

    print(f"\n{'='*60}")
    print(f"RESULTS: {passed} passed, {failed} failed")

    if failed == 0:
        print("🎉 All tests passed! Your RAG system is ready to use.")
    else:
        print("⚠️  Some tests failed. Check the errors above.")

    print_summary()

if __name__ == "__main__":
    main()
