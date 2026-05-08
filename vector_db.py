#!/usr/bin/env python3
"""
Vector Database Manager for The Chara Project RAG
Handles embeddings, storage, and retrieval using ChromaDB
"""

import os
import json
import hashlib
from typing import List, Dict, Optional, Tuple
from datetime import datetime

import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
import numpy as np
from tqdm import tqdm

from chara_scraper import PageContent


class VectorDBManager:
    """Manages vector embeddings and retrieval for Chara Project content"""

    def __init__(self,
                 db_path: str = "./chara_vector_db",
                 collection_name: str = "chara_content",
                 model_name: str = "all-MiniLM-L6-v2"):
        """
        Initialize the vector database manager

        Args:
            db_path: Path to store the ChromaDB database
            collection_name: Name of the collection to store embeddings
            model_name: Sentence transformer model for embeddings
        """
        self.db_path = db_path
        self.collection_name = collection_name
        self.model_name = model_name

        # Initialize ChromaDB client
        self.client = chromadb.PersistentClient(
            path=db_path,
            settings=Settings(
                anonymized_telemetry=False,
                allow_reset=True
            )
        )

        # Initialize embedding model
        print(f"Loading embedding model: {model_name}")
        self.embedding_model = SentenceTransformer(model_name)
        print("Embedding model loaded successfully")

        # Get or create collection
        self.collection = self.client.get_or_create_collection(
            name=collection_name,
            metadata={"description": "The Chara Project website content embeddings"}
        )

        print(f"Vector database initialized at: {db_path}")
        print(f"Collection: {collection_name}")

    def create_text_chunks(self, content: str, chunk_size: int = 500, overlap: int = 50) -> List[str]:
        """
        Split content into overlapping chunks for better retrieval

        Args:
            content: Text content to chunk
            chunk_size: Maximum characters per chunk
            overlap: Number of characters to overlap between chunks

        Returns:
            List of text chunks
        """
        if len(content) <= chunk_size:
            return [content]

        chunks = []
        start = 0

        while start < len(content):
            end = start + chunk_size

            # Try to break at sentence boundaries
            if end < len(content):
                # Look for sentence endings near the chunk boundary
                for i in range(end, max(start + chunk_size//2, end - 100), -1):
                    if content[i] in '.!?':
                        end = i + 1
                        break

            chunk = content[start:end].strip()
            if chunk:
                chunks.append(chunk)

            start = end - overlap

            # Prevent infinite loop
            if start >= len(content):
                break

        return chunks

    def generate_id(self, url: str, chunk_index: int) -> str:
        """Generate unique ID for a content chunk"""
        content_str = f"{url}_{chunk_index}"
        return hashlib.md5(content_str.encode()).hexdigest()

    def add_content(self, pages: List[PageContent], chunk_size: int = 500):
        """
        Add page content to the vector database

        Args:
            pages: List of PageContent objects to add
            chunk_size: Size of text chunks for embeddings
        """
        print(f"Processing {len(pages)} pages for vector storage...")

        documents = []
        embeddings = []
        metadatas = []
        ids = []

        for page in tqdm(pages, desc="Processing pages"):
            # Create chunks from the page content
            chunks = self.create_text_chunks(page.content, chunk_size=chunk_size)

            for i, chunk in enumerate(chunks):
                # Skip very short chunks
                if len(chunk.strip()) < 50:
                    continue

                # Create unique ID
                chunk_id = self.generate_id(page.url, i)

                # Prepare metadata
                metadata = {
                    'url': page.url,
                    'title': page.title,
                    'chunk_index': i,
                    'total_chunks': len(chunks),
                    'scraped_at': page.scraped_at.isoformat(),
                    'content_length': len(chunk),
                    'page_content_length': len(page.content)
                }

                # Add page-specific metadata
                if hasattr(page, 'metadata') and page.metadata:
                    metadata.update(page.metadata)

                documents.append(chunk)
                metadatas.append(metadata)
                ids.append(chunk_id)

        if not documents:
            print("No documents to add!")
            return

        print(f"Creating embeddings for {len(documents)} chunks...")

        # Generate embeddings in batches to avoid memory issues
        batch_size = 32
        all_embeddings = []

        for i in tqdm(range(0, len(documents), batch_size), desc="Creating embeddings"):
            batch = documents[i:i + batch_size]
            batch_embeddings = self.embedding_model.encode(batch)
            all_embeddings.extend(batch_embeddings.tolist())

        print("Adding to vector database...")

        # Add to ChromaDB
        self.collection.add(
            documents=documents,
            embeddings=all_embeddings,
            metadatas=metadatas,
            ids=ids
        )

        print(f"Successfully added {len(documents)} chunks to the vector database")

    def search(self,
               query: str,
               n_results: int = 5,
               where: Optional[Dict] = None,
               include_distances: bool = True) -> Dict:
        """
        Search for relevant content using vector similarity

        Args:
            query: Search query
            n_results: Number of results to return
            where: Optional metadata filters
            include_distances: Whether to include similarity distances

        Returns:
            Dictionary with search results
        """
        # Generate query embedding
        query_embedding = self.embedding_model.encode([query])

        # Search in ChromaDB
        results = self.collection.query(
            query_embeddings=query_embedding.tolist(),
            n_results=n_results,
            where=where,
            include=['documents', 'metadatas', 'distances']
        )

        # Format results
        formatted_results = []

        for i in range(len(results['documents'][0])):
            result = {
                'content': results['documents'][0][i],
                'metadata': results['metadatas'][0][i],
                'distance': results['distances'][0][i] if include_distances else None
            }
            formatted_results.append(result)

        return {
            'query': query,
            'results': formatted_results,
            'total_results': len(formatted_results)
        }

    def get_collection_stats(self) -> Dict:
        """Get statistics about the collection"""
        count = self.collection.count()

        return {
            'total_chunks': count,
            'collection_name': self.collection_name,
            'embedding_model': self.model_name,
            'db_path': self.db_path
        }

    def clear_collection(self):
        """Clear all data from the collection"""
        print("Clearing collection...")
        self.collection.delete(where={})
        print("Collection cleared")

    def reset_database(self):
        """Reset the entire database"""
        print("Resetting database...")
        self.client.reset()

        # Recreate collection
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"description": "The Chara Project website content embeddings"}
        )
        print("Database reset complete")


def main():
    """Main function to test the vector database"""
    import sys
    
    # Check if running in non-interactive mode (for CI/CD builds)
    non_interactive = not sys.stdin.isatty() or '--non-interactive' in sys.argv or '--force' in sys.argv

    # Initialize vector database
    vector_db = VectorDBManager()

    # Check if we have scraped content
    if os.path.exists("chara_content.json"):
        print("Loading scraped content...")

        with open("chara_content.json", 'r', encoding='utf-8') as f:
            data = json.load(f)

        # Convert to PageContent objects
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

        # Check current collection stats
        stats = vector_db.get_collection_stats()
        print(f"Current collection stats: {stats}")

        if stats['total_chunks'] == 0:
            print("No content in vector database. Adding scraped content...")
            vector_db.add_content(pages)
        else:
            if non_interactive:
                # In non-interactive mode (CI/CD), always rebuild
                print(f"Non-interactive mode: Rebuilding database with {len(pages)} pages...")
                vector_db.clear_collection()
                vector_db.add_content(pages)
            else:
                choice = input(f"Found {stats['total_chunks']} chunks in database. Rebuild? (y/N): ")
                if choice.lower() == 'y':
                    vector_db.clear_collection()
                    vector_db.add_content(pages)

        # Test search functionality
        print("\n" + "="*50)
        print("Testing search functionality")
        print("="*50)

        test_queries = [
            "How to study the Bible",
            "CHARA method",
            "Bible translation",
            "engaging neighbors in Bible study",
            "context and history in Bible study"
        ]

        for query in test_queries:
            print(f"\nQuery: {query}")
            print("-" * 30)

            results = vector_db.search(query, n_results=3)

            for i, result in enumerate(results['results']):
                print(f"Result {i+1} (distance: {result['distance']:.3f}):")
                print(f"Title: {result['metadata']['title']}")
                print(f"URL: {result['metadata']['url']}")
                print(f"Content: {result['content'][:200]}...")
                print()

    else:
        print("No scraped content found. Please run chara_scraper.py first.")


if __name__ == "__main__":
    main()
