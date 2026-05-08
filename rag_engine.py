#!/usr/bin/env python3
"""
RAG Engine for The Chara Project
Combines retrieval from vector database with language model generation
"""

import os
import json
from typing import List, Dict, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass
from dotenv import load_dotenv

from vector_db import VectorDBManager
from chara_scraper import CharaProjectScraper, PageContent

# Load environment variables from .env file
load_dotenv()


@dataclass
class RAGResponse:
    """Structure for RAG system responses"""
    query: str
    answer: str
    sources: List[Dict]
    confidence: float
    generated_at: datetime


class CharaRAGEngine:
    """RAG Engine specifically for The Chara Project content"""

    def __init__(self,
                 vector_db_path: str = "./chara_vector_db",
                 use_openai: bool = False,
                 openai_api_key: Optional[str] = None):
        """
        Initialize the RAG engine

        Args:
            vector_db_path: Path to the vector database
            use_openai: Whether to use OpenAI for generation
            openai_api_key: OpenAI API key if using OpenAI
        """
        # Initialize vector database
        self.vector_db = VectorDBManager(db_path=vector_db_path)

        self.use_openai = use_openai

        if use_openai:
            if not openai_api_key:
                openai_api_key = os.getenv("OPENAI_API_KEY")

            if not openai_api_key:
                raise ValueError("OpenAI API key required when use_openai=True")

            import openai
            self.openai_client = openai.OpenAI(api_key=openai_api_key)
        else:
            self.openai_client = None

        # System prompt for The Chara Project
        self.system_prompt = """
You are a helpful assistant for The Chara Project, a nonprofit organization focused on Bible study education.

The Chara Project's mission is to build confidence in studying the Bible on your own and with your neighbor, regardless of faith background. They developed the CHARA Bible Study Guide methodology which stands for:
- Context: Understanding the text surrounding the passage
- History: Understanding the history and culture of the ancient world
- Author: Understanding the author's purpose and writing style
- Research: Digging deeper through word and translation study
- Apply: Identifying how to apply the passage to your life

Your role is to:
1. Answer questions about Bible study methods, particularly the CHARA methodology
2. Provide guidance on Bible study resources and approaches
3. Help people understand how to engage neighbors in Bible study
4. Share information about The Chara Project's resources and tools
5. Always be encouraging and accessible to people of all faith backgrounds

CRITICAL REQUIREMENTS:
1. You MUST ALWAYS include links to the original source documents in your responses. Without exception, every answer must include clickable links to the specific pages from The Chara Project website where the information can be found. Format links as: "For more information, visit [Page Title](URL)"
2. Stay strictly within the provided context from The Chara Project's website and limit your your answers to ONLY build on this context.
3. You do not use your internal knowledge and you do not make things up.

If the context doesn't contain enough information to answer a question, say so and suggest they visit thecharaproject.com for more information.

Be warm, encouraging, and educational in your responses. Remember that the goal is to build confidence in Bible study, not to provide theological interpretations.
"""

    def retrieve_relevant_content(self, query: str, n_results: int = 5) -> List[Dict]:
        """
        Retrieve relevant content from the vector database

        Args:
            query: User query
            n_results: Number of results to retrieve

        Returns:
            List of relevant content chunks with metadata
        """
        search_results = self.vector_db.search(query, n_results=n_results)

        # Filter and enhance results
        filtered_results = []
        for result in search_results['results']:
            # Only include results with reasonable similarity (distance < 1.5)
            if result['distance'] < 1.5:
                filtered_results.append(result)

        return filtered_results

    def create_context_from_results(self, results: List[Dict]) -> str:
        """
        Create context string from retrieval results

        Args:
            results: List of retrieval results

        Returns:
            Formatted context string
        """
        if not results:
            return "No relevant context found in The Chara Project content."

        context_parts = []

        for i, result in enumerate(results):
            title = result['metadata'].get('title', 'Unknown')
            url = result['metadata'].get('url', '')
            content = result['content']

            context_part = f"""
Source {i+1}: {title}
URL: {url}
Content: {content}
---"""
            context_parts.append(context_part)

        return "\n".join(context_parts)

    def generate_response_openai(self, query: str, context: str) -> str:
        """
        Generate response using OpenAI

        Args:
            query: User query
            context: Retrieved context

        Returns:
            Generated response
        """
        if not self.openai_client:
            raise ValueError("OpenAI client not initialized")

        messages = [
            {"role": "system", "content": self.system_prompt},
            {"role": "user", "content": f"""
Context from The Chara Project website:
{context}

Question: {query}

CRITICAL INSTRUCTIONS:
1. You MUST include actual clickable links to source pages in your response
2. Use the EXACT URLs provided in the "URL:" fields from the context above
3. Format links as [Page Title](URL) using the actual URLs, not placeholder text
4. Every answer MUST end with a "Sources:" section listing all relevant links
5. Do not use generic URLs like "thecharaproject.com" - use the specific page URLs provided

Example format for ending your response:
Sources:
- [How to Study the Bible - The Chara Bible Study Guide](https://www.thecharaproject.com/charaguide)
- [How to Engage Your Neighbor in Bible Study](https://www.thecharaproject.com/neighbor)

If the context doesn't contain enough information, say so and suggest visiting thecharaproject.com for more details.
"""}
        ]

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=messages,
                max_tokens=500,
                temperature=0.7
            )

            return response.choices[0].message.content.strip()

        except Exception as e:
            return f"Error generating response: {str(e)}"

    def generate_response_template(self, query: str, context: str, results: List[Dict]) -> str:
        """
        Generate response using template-based approach (when OpenAI not available)

        Args:
            query: User query
            context: Retrieved context
            results: Retrieval results for source information

        Returns:
            Template-based response
        """
        if not results:
            return """I don't have specific information about that topic in The Chara Project content.

For comprehensive information about Bible study methods, the CHARA methodology, and resources for studying with neighbors, please visit:
- [The Chara Project Homepage](https://www.thecharaproject.com/)
- [CHARA Bible Study Guide](https://www.thecharaproject.com/charaguide)
- [How to Engage Your Neighbor](https://www.thecharaproject.com/neighbor)

The Chara Project offers:
- The CHARA Bible Study Guide (Context, History, Author, Research, Apply)
- Articles on Bible study fundamentals
- Resources for engaging neighbors in Bible study
- Group study guides and materials

Is there a specific aspect of Bible study or The Chara Project's approach you'd like to know more about?"""

        # Extract key information from results
        titles = [r['metadata'].get('title', 'Unknown') for r in results]
        urls = [r['metadata'].get('url', '') for r in results]
        main_content = results[0]['content'] if results else ""

        # Create links section
        links_section = "\n\n**Sources:**\n"
        for i, (title, url) in enumerate(zip(titles[:3], urls[:3])):  # Show top 3 sources
            if url:
                links_section += f"- [{title}]({url})\n"
            else:
                links_section += f"- {title}\n"

        # Create a structured response
        response = f"""Based on The Chara Project's resources, here's what I can share about your question:

{main_content[:300]}{"..." if len(main_content) > 300 else ""}

This information comes from The Chara Project's materials on Bible study methodology. The Chara Project teaches the CHARA method:
- **C**ontext: Understanding surrounding text
- **H**istory: Learning about ancient culture
- **A**uthor: Understanding purpose and style
- **R**esearch: Digging deeper into original language
- **A**pply: Applying to your life

{links_section}

For more detailed information and additional resources, visit [The Chara Project](https://www.thecharaproject.com/).

Sources: {', '.join(set(titles[:3]))}"""

        return response

    def calculate_confidence(self, results: List[Dict], query: str) -> float:
        """
        Calculate confidence score based on retrieval results

        Args:
            results: Retrieval results
            query: Original query

        Returns:
            Confidence score between 0 and 1
        """
        if not results:
            return 0.0

        # Base confidence on similarity scores (lower distance = higher confidence)
        distances = [r['distance'] for r in results]
        avg_distance = sum(distances) / len(distances)

        # Convert distance to confidence (distance of 0 = confidence 1, distance of 1 = confidence 0)
        confidence = max(0.0, min(1.0, 1.0 - avg_distance))

        # Boost confidence if we have multiple relevant results
        if len(results) >= 3 and confidence > 0.5:
            confidence = min(1.0, confidence * 1.2)

        return confidence

    def query(self, question: str, n_results: int = 5) -> RAGResponse:
        """
        Main query method for the RAG engine

        Args:
            question: User question
            n_results: Number of retrieval results to consider

        Returns:
            RAGResponse object with answer and metadata
        """
        # Retrieve relevant content
        results = self.retrieve_relevant_content(question, n_results=n_results)

        # Create context
        context = self.create_context_from_results(results)

        # Generate response
        if self.use_openai and self.openai_client:
            answer = self.generate_response_openai(question, context)
        else:
            answer = self.generate_response_template(question, context, results)

        # Calculate confidence
        confidence = self.calculate_confidence(results, question)

        # Prepare sources
        sources = []
        for result in results:
            source = {
                'title': result['metadata'].get('title', 'Unknown'),
                'url': result['metadata'].get('url', ''),
                'content_preview': result['content'][:200] + "..." if len(result['content']) > 200 else result['content'],
                'similarity_score': 1.0 - result['distance']  # Convert distance to similarity
            }
            sources.append(source)

        return RAGResponse(
            query=question,
            answer=answer,
            sources=sources,
            confidence=confidence,
            generated_at=datetime.now()
        )

    def batch_query(self, questions: List[str]) -> List[RAGResponse]:
        """
        Process multiple queries in batch

        Args:
            questions: List of questions

        Returns:
            List of RAGResponse objects
        """
        responses = []
        for question in questions:
            response = self.query(question)
            responses.append(response)

        return responses

    def get_system_info(self) -> Dict:
        """Get information about the RAG system"""
        db_stats = self.vector_db.get_collection_stats()

        return {
            'rag_engine': 'The Chara Project RAG',
            'vector_db_stats': db_stats,
            'generation_method': 'OpenAI GPT-3.5' if self.use_openai else 'Template-based',
            'system_prompt_length': len(self.system_prompt),
            'initialized_at': datetime.now().isoformat()
        }


def main():
    """Main function to test the RAG engine"""

    # Check if vector database exists
    if not os.path.exists("./chara_vector_db"):
        print("Vector database not found. Please run vector_db.py first to create embeddings.")
        return

    # Initialize RAG engine
    print("Initializing Chara RAG Engine...")

    # Try to use OpenAI if API key is available
    use_openai = bool(os.getenv("OPENAI_API_KEY"))

    rag_engine = CharaRAGEngine(use_openai=use_openai)

    # Print system info
    info = rag_engine.get_system_info()
    print(f"System Info: {json.dumps(info, indent=2)}")

    # Test queries
    test_questions = [
        "What is the CHARA method for Bible study?",
        "How do I choose a Bible translation?",
        "How can I engage my neighbor in Bible study?",
        "What resources does The Chara Project offer?",
        "How do I understand the context of a Bible passage?",
        "What is the purpose of The Chara Project?",
        "How do I start a Bible study group?",
        "What should I know about Bible authors?"
    ]

    print("\n" + "="*60)
    print("Testing RAG Engine with Sample Questions")
    print("="*60)

    for i, question in enumerate(test_questions, 1):
        print(f"\n{i}. Question: {question}")
        print("-" * 50)

        response = rag_engine.query(question)

        print(f"Confidence: {response.confidence:.2f}")
        print(f"Answer: {response.answer}")
        print(f"Sources: {len(response.sources)} sources used")

        if response.sources:
            print("Top source:")
            print(f"  - {response.sources[0]['title']}")
            print(f"  - {response.sources[0]['url']}")

        print()

    # Interactive mode
    print("\n" + "="*60)
    print("Interactive Mode - Ask questions about The Chara Project!")
    print("Type 'quit' to exit")
    print("="*60)

    while True:
        user_question = input("\nYour question: ").strip()

        if user_question.lower() in ['quit', 'exit', 'q']:
            break

        if not user_question:
            continue

        response = rag_engine.query(user_question)

        print(f"\nAnswer (Confidence: {response.confidence:.2f}):")
        print(response.answer)

        if response.sources:
            print(f"\nSources ({len(response.sources)} found):")
            for i, source in enumerate(response.sources[:3], 1):
                print(f"  {i}. {source['title']} (Score: {source['similarity_score']:.2f})")

    print("Thanks for using The Chara Project RAG Engine!")


if __name__ == "__main__":
    main()
