#!/usr/bin/env python3
"""
The Chara Project RAG System - Demo Script
A simple demonstration of the RAG system capabilities
"""

import os
import sys
import json
from datetime import datetime


def check_system_status():
    """Check if all components are properly set up"""
    print("🔍 Checking system status...")

    status = {
        'scraped_content': os.path.exists('chara_content.json'),
        'vector_db': os.path.exists('chara_vector_db'),
        'dependencies': True
    }

    # Check dependencies
    required_modules = ['requests', 'chromadb', 'sentence_transformers', 'fastapi']
    for module in required_modules:
        try:
            __import__(module.replace('-', '_'))
        except ImportError:
            status['dependencies'] = False
            break

    print(f"✅ Scraped content: {'✓' if status['scraped_content'] else '✗'}")
    print(f"✅ Vector database: {'✓' if status['vector_db'] else '✗'}")
    print(f"✅ Dependencies: {'✓' if status['dependencies'] else '✗'}")

    return all(status.values())


def show_scraped_content_stats():
    """Display statistics about scraped content"""
    if not os.path.exists('chara_content.json'):
        print("❌ No scraped content found")
        return

    print("\n📊 Scraped Content Statistics:")

    with open('chara_content.json', 'r', encoding='utf-8') as f:
        data = json.load(f)

    total_pages = len(data)
    total_chars = sum(len(item['content']) for item in data)

    print(f"Total pages: {total_pages}")
    print(f"Total content: {total_chars:,} characters")
    print(f"Average page size: {total_chars//total_pages:,} characters")

    # Show sample titles
    print("\nSample page titles:")
    for i, item in enumerate(data[:5]):
        title = item['title'] or 'Untitled'
        print(f"  {i+1}. {title}")

    if len(data) > 5:
        print(f"  ... and {len(data)-5} more pages")


def demo_rag_queries():
    """Demonstrate RAG system with sample queries"""
    print("\n🤖 Testing RAG System...")

    try:
        from rag_engine import CharaRAGEngine

        # Initialize RAG engine
        use_openai = bool(os.getenv("OPENAI_API_KEY"))
        print(f"Initializing RAG engine (OpenAI: {'enabled' if use_openai else 'disabled'})...")

        rag_engine = CharaRAGEngine(use_openai=use_openai)

        # Sample questions
        demo_questions = [
            "What is the CHARA method for Bible study?",
            "How do I choose a Bible translation?",
            "How can I engage my neighbor in Bible study?",
            "What resources does The Chara Project offer?",
            "How do I understand the context of a Bible passage?"
        ]

        print("\n🎯 Demo Questions and Responses:")
        print("=" * 60)

        for i, question in enumerate(demo_questions[:3], 1):  # Limit to 3 for demo
            print(f"\n{i}. Question: {question}")
            print("-" * 50)

            try:
                response = rag_engine.query(question)

                print(f"Confidence: {response.confidence:.2f}")
                print(f"Sources: {len(response.sources)}")
                print(f"Answer: {response.answer[:300]}...")

                if response.sources:
                    print(f"Top source: {response.sources[0]['title']}")

            except Exception as e:
                print(f"Error: {str(e)}")

        print("\n✅ RAG system demo completed!")

    except ImportError as e:
        print(f"❌ Cannot import RAG engine: {str(e)}")
        print("Please run setup_rag.py first")
    except Exception as e:
        print(f"❌ Error testing RAG system: {str(e)}")


def interactive_demo():
    """Run an interactive demo session"""
    print("\n💬 Interactive Demo Mode")
    print("Ask questions about The Chara Project and Bible study!")
    print("Type 'quit' to exit, 'help' for examples")
    print("-" * 50)

    try:
        from rag_engine import CharaRAGEngine

        use_openai = bool(os.getenv("OPENAI_API_KEY"))
        rag_engine = CharaRAGEngine(use_openai=use_openai)

        example_questions = [
            "What is the CHARA Bible study method?",
            "How do I engage neighbors in Bible study?",
            "What Bible translation should I choose?",
            "How do I understand biblical context?",
            "What does The Chara Project offer?"
        ]

        while True:
            user_input = input("\nYour question: ").strip()

            if user_input.lower() in ['quit', 'exit', 'q']:
                print("Thanks for trying the demo! 👋")
                break
            elif user_input.lower() in ['help', 'examples']:
                print("\nExample questions you can ask:")
                for i, q in enumerate(example_questions, 1):
                    print(f"  {i}. {q}")
                continue
            elif not user_input:
                continue

            try:
                print("🔍 Searching...")
                response = rag_engine.query(user_input)

                print(f"\n📊 Confidence: {response.confidence:.2f}")
                print(f"📚 Sources found: {len(response.sources)}")
                print(f"\n💡 Answer:\n{response.answer}")

                if response.sources and response.confidence > 0.3:
                    print(f"\n🔗 Primary source: {response.sources[0]['title']}")

            except Exception as e:
                print(f"❌ Error: {str(e)}")

    except ImportError:
        print("❌ RAG engine not available. Please run setup first.")
    except KeyboardInterrupt:
        print("\nDemo interrupted. Goodbye! 👋")


def main():
    """Main demo function"""
    print("🎉 The Chara Project RAG System Demo")
    print("=" * 50)
    print("This demo will show you the capabilities of the RAG system")
    print("built specifically for The Chara Project's Bible study resources.")
    print()

    # Check system status
    if not check_system_status():
        print("\n❌ System not properly set up!")
        print("Please run: python setup_rag.py")
        return

    # Show content stats
    show_scraped_content_stats()

    # Menu
    while True:
        print("\n" + "="*50)
        print("Demo Options:")
        print("1. Run automated demo queries")
        print("2. Interactive question mode")
        print("3. Start web interface")
        print("4. Show system info")
        print("5. Exit")

        choice = input("\nSelect option (1-5): ").strip()

        if choice == '1':
            demo_rag_queries()
        elif choice == '2':
            interactive_demo()
        elif choice == '3':
            print("\n🌐 Starting web interface...")
            print("The web interface will start at: http://localhost:8000")
            print("Press Ctrl+C to stop it and return to demo")
            try:
                import subprocess
                subprocess.run([sys.executable, "web_interface.py"])
            except KeyboardInterrupt:
                print("\nWeb interface stopped.")
            except Exception as e:
                print(f"Error starting web interface: {str(e)}")
        elif choice == '4':
            show_system_info()
        elif choice == '5':
            print("Thanks for trying The Chara Project RAG Demo! 👋")
            break
        else:
            print("Invalid choice. Please select 1-5.")


def show_system_info():
    """Display detailed system information"""
    print("\n🔧 System Information:")
    print("-" * 30)

    # Python version
    print(f"Python: {sys.version.split()[0]}")

    # Check OpenAI
    openai_status = "✓ Available" if os.getenv("OPENAI_API_KEY") else "✗ Not configured"
    print(f"OpenAI API: {openai_status}")

    # File sizes
    if os.path.exists('chara_content.json'):
        size_mb = os.path.getsize('chara_content.json') / 1024 / 1024
        print(f"Content file: {size_mb:.1f} MB")

    # Vector DB info
    if os.path.exists('chara_vector_db'):
        try:
            from vector_db import VectorDBManager
            db = VectorDBManager()
            stats = db.get_collection_stats()
            print(f"Vector chunks: {stats['total_chunks']}")
            print(f"Embedding model: {stats['embedding_model']}")
        except:
            print("Vector DB: Present but cannot read stats")

    # Dependencies status
    deps_status = []
    required = ['requests', 'chromadb', 'sentence_transformers', 'fastapi', 'uvicorn']
    for dep in required:
        try:
            __import__(dep.replace('-', '_'))
            deps_status.append(f"✓ {dep}")
        except ImportError:
            deps_status.append(f"✗ {dep}")

    print(f"Dependencies: {len([d for d in deps_status if '✓' in d])}/{len(required)} installed")

    print(f"Demo run at: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\nDemo interrupted. Goodbye! 👋")
    except Exception as e:
        print(f"\n❌ Demo error: {str(e)}")
        print("Please check your setup and try again.")
