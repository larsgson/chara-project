#!/usr/bin/env python3
"""
The Chara Project Web Scraper using fetch tool
Alternative scraper that bypasses bot detection
"""

import os
import re
import json
import subprocess
from datetime import datetime
from typing import List, Dict, Optional
from urllib.parse import urljoin
from dataclasses import dataclass

from bs4 import BeautifulSoup


@dataclass
class PageContent:
    """Data structure for scraped page content"""
    url: str
    title: str
    content: str
    metadata: Dict
    scraped_at: datetime


class FetchScraper:
    """Scraper that uses the fetch tool to bypass bot detection"""

    def __init__(self, base_url: str = "https://www.thecharaproject.com"):
        self.base_url = base_url
        self.scraped_content: List[PageContent] = []

        # Priority pages to scrape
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

    def fetch_url(self, url: str) -> Optional[str]:
        """Use the fetch tool to get page content"""
        try:
            # Use Claude's fetch tool via subprocess
            # This is a workaround since we can't call the tool directly
            print(f"Attempting to fetch: {url}")

            # For now, we'll return None and handle this manually
            # The user will need to run this with the actual fetch tool
            return None

        except Exception as e:
            print(f"Error fetching {url}: {str(e)}")
            return None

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
            r'Back\s*$',
            r'Select Page',
            r'Follow\s*-\s*Follow.*',
            r'First Name.*Last Name.*Email.*Subscribe',
            r'We respect your privacy.*',
            r'Success!',
            r'COPYRIGHT.*PRIVACY POLICY.*TERMS.*CONDITIONS'
        ]

        for pattern in noise_patterns:
            text = re.sub(pattern, '', text, flags=re.IGNORECASE | re.DOTALL)

        return text.strip()

    def extract_content(self, html: str, url: str) -> Dict:
        """Extract meaningful content from HTML"""
        soup = BeautifulSoup(html, 'html.parser')

        # Try to get page title
        title = ""
        if soup.title:
            title = soup.title.get_text().strip()

        # Remove script and style elements
        for script in soup(["script", "style"]):
            script.decompose()

        # Get main content
        main_content = soup.get_text()
        main_content = self.clean_text(main_content)

        # Extract specific sections
        sections = {}

        # Look for headings
        headings = soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6'])
        sections['headings'] = [h.get_text().strip() for h in headings if h.get_text().strip()]

        # Look for paragraphs
        paragraphs = soup.find_all('p')
        sections['paragraphs'] = [self.clean_text(p.get_text()) for p in paragraphs if p.get_text().strip()]

        # Look for list items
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
            'paragraphs_count': len([p for p in sections.get('paragraphs', []) if len(p) > 20])
        }

        return {
            'title': title,
            'content': main_content,
            'sections': sections,
            'metadata': metadata
        }

    def process_manual_content(self, content_dict: Dict) -> List[PageContent]:
        """Process manually fetched content"""
        scraped_pages = []

        for url, html_content in content_dict.items():
            try:
                extracted = self.extract_content(html_content, url)

                # Skip if content is too short
                if len(extracted['content']) < 50:
                    print(f"Skipping {url} - content too short")
                    continue

                page_content = PageContent(
                    url=url,
                    title=extracted['title'],
                    content=extracted['content'],
                    metadata=extracted['metadata'],
                    scraped_at=datetime.now()
                )

                scraped_pages.append(page_content)
                print(f"Processed: {page_content.title} ({len(page_content.content)} chars)")

            except Exception as e:
                print(f"Error processing {url}: {str(e)}")

        self.scraped_content = scraped_pages
        return scraped_pages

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

    def get_urls_to_fetch(self) -> List[str]:
        """Get list of URLs that need to be fetched"""
        urls = []
        for path in self.priority_pages:
            urls.append(urljoin(self.base_url, path))
        return urls


def main():
    """Main function - provides instructions for manual fetching"""
    scraper = FetchScraper()
    urls = scraper.get_urls_to_fetch()

    print("Fetch Scraper for The Chara Project")
    print("="*50)
    print("This script requires manual fetching due to bot protection.")
    print("Please use the fetch tool to get content for these URLs:")
    print()

    for i, url in enumerate(urls, 1):
        print(f"{i:2d}. {url}")

    print()
    print("After fetching all URLs, create a content dictionary and call:")
    print("scraper.process_manual_content(content_dict)")
    print("scraper.save_content()")

    return scraper


if __name__ == "__main__":
    main()
