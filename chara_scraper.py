#!/usr/bin/env python3
"""
The Chara Project Web Scraper
Comprehensive scraper for thecharaproject.com content
"""

import os
import re
import time
import json
import asyncio
from datetime import datetime
from typing import List, Dict, Set, Optional
from urllib.parse import urljoin, urlparse
from dataclasses import dataclass

import requests
from bs4 import BeautifulSoup
import aiohttp
from asyncio_throttle import Throttler


@dataclass
class PageContent:
    """Data structure for scraped page content"""
    url: str
    title: str
    content: str
    metadata: Dict
    scraped_at: datetime


class CharaProjectScraper:
    """Scraper specifically designed for The Chara Project website"""

    def __init__(self, base_url: str = "https://www.thecharaproject.com"):
        self.base_url = base_url
        self.visited_urls: Set[str] = set()
        self.scraped_content: List[PageContent] = []
        self.session = requests.Session()

        # Set headers to mimic a real browser
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
        })

        # Priority pages to ensure we get all important content
        self.priority_pages = [
            '/',
            '/content',
            '/charaguide',
            '/neighbor',
            '/groups',
            '/videos-podcasts',
            '/bible-studies',
            '/chara-in-action',
            '/events',
            '/recommended',
            '/purpose',
            '/team',
            '/biblical-foundations',
            '/contact',
            '/shop',
            '/give'
        ]

        # Content selectors for different types of pages
        self.content_selectors = [
            'main',
            '.Main-content',
            '.sqs-layout',
            '.content',
            'article',
            '.post-content',
            '.page-content'
        ]

    def is_valid_url(self, url: str) -> bool:
        """Check if URL belongs to The Chara Project domain"""
        parsed = urlparse(url)
        return parsed.netloc in ['www.thecharaproject.com', 'thecharaproject.com']

    def clean_text(self, text: str) -> str:
        """Clean and normalize text content"""
        if not text:
            return ""

        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        text = text.strip()

        # Remove common navigation and footer text
        noise_patterns = [
            r'Cart\s+0\s+Sign In',
            r'My Account',
            r'Copyright.*The Chara Project',
            r'Hours\s*$',
            r'Back\s*$'
        ]

        for pattern in noise_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE)

        return text.strip()

    def extract_content(self, soup: BeautifulSoup, url: str) -> Dict:
        """Extract meaningful content from a page"""

        # Try to get page title
        title = ""
        if soup.title:
            title = soup.title.get_text().strip()

        # Try different selectors to find main content
        main_content = ""
        for selector in self.content_selectors:
            content_elem = soup.select_one(selector)
            if content_elem:
                main_content = content_elem.get_text()
                break

        # If no main content found, get all text
        if not main_content:
            main_content = soup.get_text()

        main_content = self.clean_text(main_content)

        # Extract specific sections for Chara Project
        sections = {}

        # Look for headings and structured content
        headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        sections['headings'] = [h.get_text().strip() for h in headings if h.get_text().strip()]

        # Look for article content
        articles = soup.find_all('article')
        if articles:
            sections['articles'] = [self.clean_text(article.get_text()) for article in articles]

        # Look for list items (common in Chara content)
        lists = soup.find_all(['ul', 'ol'])
        list_content = []
        for ul in lists:
            items = [li.get_text().strip() for li in ul.find_all('li')]
            if items:
                list_content.extend(items)
        if list_content:
            sections['lists'] = list_content

        # Extract metadata
        metadata = {
            'url': url,
            'title': title,
            'headings_count': len(sections.get('headings', [])),
            'content_length': len(main_content),
            'has_articles': len(sections.get('articles', [])) > 0,
            'has_lists': len(sections.get('lists', [])) > 0
        }

        return {
            'title': title,
            'content': main_content,
            'sections': sections,
            'metadata': metadata
        }

    def scrape_page(self, url: str) -> Optional[PageContent]:
        """Scrape a single page"""
        if url in self.visited_urls:
            return None

        try:
            print(f"Scraping: {url}")
            response = self.session.get(url, timeout=30)
            response.raise_for_status()

            soup = BeautifulSoup(response.text, 'html.parser')
            extracted = self.extract_content(soup, url)

            # Skip if content is too short (likely error pages)
            if len(extracted['content']) < 100:
                print(f"Skipping {url} - content too short")
                return None

            page_content = PageContent(
                url=url,
                title=extracted['title'],
                content=extracted['content'],
                metadata=extracted['metadata'],
                scraped_at=datetime.now()
            )

            self.visited_urls.add(url)
            self.scraped_content.append(page_content)

            return page_content

        except Exception as e:
            print(f"Error scraping {url}: {str(e)}")
            return None

    def discover_urls(self, soup: BeautifulSoup, base_url: str) -> Set[str]:
        """Discover URLs from a page"""
        urls = set()

        # Find all links
        links = soup.find_all('a', href=True)

        for link in links:
            href = link['href']

            # Convert relative URLs to absolute
            full_url = urljoin(base_url, href)

            # Only include URLs from The Chara Project domain
            if self.is_valid_url(full_url):
                # Clean up URL (remove fragments, query params that don't matter)
                parsed = urlparse(full_url)
                clean_url = f"{parsed.scheme}://{parsed.netloc}{parsed.path}"

                # Remove trailing slash for consistency
                if clean_url.endswith('/') and len(clean_url) > 1:
                    clean_url = clean_url[:-1]

                urls.add(clean_url)

        return urls

    def crawl_site(self, max_pages: int = 100) -> List[PageContent]:
        """Crawl the entire Chara Project site"""
        print("Starting crawl of The Chara Project website...")

        # Start with priority pages
        urls_to_visit = [urljoin(self.base_url, path) for path in self.priority_pages]
        discovered_urls = set()

        pages_scraped = 0

        while urls_to_visit and pages_scraped < max_pages:
            url = urls_to_visit.pop(0)

            if url in self.visited_urls:
                continue

            # Scrape the page
            page_content = self.scrape_page(url)

            if page_content:
                pages_scraped += 1
                print(f"Scraped {pages_scraped}/{max_pages}: {page_content.title}")

                # Discover new URLs from this page
                try:
                    response = self.session.get(url, timeout=30)
                    soup = BeautifulSoup(response.text, 'html.parser')
                    new_urls = self.discover_urls(soup, url)

                    for new_url in new_urls:
                        if new_url not in self.visited_urls and new_url not in urls_to_visit:
                            urls_to_visit.append(new_url)
                            discovered_urls.add(new_url)

                except Exception as e:
                    print(f"Error discovering URLs from {url}: {str(e)}")

            # Be respectful with delays
            time.sleep(1)

        print(f"Crawl complete! Scraped {len(self.scraped_content)} pages")
        print(f"Discovered {len(discovered_urls)} additional URLs")

        return self.scraped_content

    def save_content(self, filename: str = "chara_content.json"):
        """Save scraped content to JSON file"""
        content_data = []

        for page in self.scraped_content:
            content_data.append({
                'url': page.url,
                'title': page.title,
                'content': page.content,
                'metadata': page.metadata,
                'scraped_at': page.scraped_at.isoformat()
            })

        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(content_data, f, indent=2, ensure_ascii=False)

        print(f"Saved {len(content_data)} pages to {filename}")

    def load_content(self, filename: str = "chara_content.json") -> List[PageContent]:
        """Load previously scraped content"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)

            content = []
            for item in data:
                page = PageContent(
                    url=item['url'],
                    title=item['title'],
                    content=item['content'],
                    metadata=item['metadata'],
                    scraped_at=datetime.fromisoformat(item['scraped_at'])
                )
                content.append(page)

            self.scraped_content = content
            print(f"Loaded {len(content)} pages from {filename}")
            return content

        except FileNotFoundError:
            print(f"File {filename} not found")
            return []
        except Exception as e:
            print(f"Error loading content: {str(e)}")
            return []


def main():
    """Main function to run the scraper"""
    scraper = CharaProjectScraper()

    # Check if we have existing content
    existing_content = scraper.load_content()

    if not existing_content:
        print("No existing content found. Starting fresh scrape...")
        content = scraper.crawl_site(max_pages=50)  # Limit for initial run
        scraper.save_content()
    else:
        print(f"Found {len(existing_content)} existing pages.")
        choice = input("Do you want to re-scrape? (y/N): ")
        if choice.lower() == 'y':
            content = scraper.crawl_site(max_pages=50)
            scraper.save_content()
        else:
            content = existing_content

    # Print summary
    print(f"\nScraping Summary:")
    print(f"Total pages: {len(content)}")
    for page in content[:5]:  # Show first 5 pages
        print(f"  - {page.title} ({len(page.content)} chars)")

    if len(content) > 5:
        print(f"  ... and {len(content) - 5} more pages")


if __name__ == "__main__":
    main()
