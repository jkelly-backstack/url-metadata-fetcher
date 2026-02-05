#!/usr/bin/env python3
"""
URL Metadata Fetcher - Extract metadata from any URL

Usage:
    python url_metadata.py <url>          # Single URL
    python url_metadata.py --file urls.txt # Batch from file
    python url_metadata.py --json <url>    # JSON output

Features:
- Extracts title, description, images, Open Graph tags
- Favicon detection
- Content type detection
- JSON output for API integration
"""

import argparse
import json
import re
import sys
from html import unescape
from urllib.parse import urlparse, urljoin
import requests
from bs4 import BeautifulSoup


class URLMetadataFetcher:
    def __init__(self, timeout=10):
        self.timeout = timeout
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })

    def fetch(self, url):
        """Fetch metadata from a URL."""
        try:
            response = self.session.get(url, timeout=self.timeout, allow_redirects=True)
            response.raise_for_status()
            return self._parse(response, url)
        except requests.RequestException as e:
            return {'error': str(e), 'url': url}

    def _parse(self, response, url):
        """Parse HTML and extract metadata."""
        soup = BeautifulSoup(response.content, 'html.parser')
        parsed = urlparse(url)
        
        metadata = {
            'url': url,
            'final_url': response.url,
            'status_code': response.status_code,
            'content_type': response.headers.get('Content-Type', ''),
            'title': self._get_title(soup),
            'description': self._get_description(soup),
            'favicon': self._get_favicon(soup, parsed),
            'images': self._get_images(soup, parsed),
            'og_tags': self._get_og_tags(soup),
            'twitter_tags': self._get_twitter_tags(soup),
            'site_name': self._get_meta(soup, 'og:site_name'),
            'author': self._get_meta(soup, 'author'),
        }
        
        return metadata

    def _get_title(self, soup):
        """Extract page title."""
        title = soup.title.string if soup.title else ''
        og_title = self._get_meta(soup, 'og:title')
        return og_title or title

    def _get_description(self, soup):
        """Extract page description."""
        desc = self._get_meta(soup, 'description')
        og_desc = self._get_meta(soup, 'og:description')
        return og_desc or desc

    def _get_meta(self, soup, property_or_name):
        """Get meta tag content."""
        # Try property first (Open Graph)
        tag = soup.find('meta', property=property_or_name)
        if tag and tag.get('content'):
            return unescape(tag['content'])
        
        # Try name attribute
        tag = soup.find('meta', attrs={'name': property_or_name})
        if tag and tag.get('content'):
            return unescape(tag['content'])
        
        return None

    def _get_favicon(self, soup, parsed):
        """Extract favicon URL."""
        # Try standard favicon link
        favicon = soup.find('link', rel='icon') or soup.find('link', rel='shortcut icon')
        if favicon and favicon.get('href'):
            href = favicon['href']
            if href.startswith('/'):
                return f"{parsed.scheme}://{parsed.netloc}{href}"
            elif href.startswith('http'):
                return href
            else:
                return urljoin(f"{parsed.scheme}://{parsed.netloc}/", href)
        
        # Fallback to /favicon.ico
        return f"{parsed.scheme}://{parsed.netloc}/favicon.ico"

    def _get_images(self, soup, parsed):
        """Extract all relevant images."""
        images = []
        
        # Open Graph image
        og_image = self._get_meta(soup, 'og:image')
        if og_image:
            images.append({'type': 'og', 'url': self._resolve_url(og_image, parsed)})
        
        # Twitter image
        twitter_image = self._get_meta(soup, 'twitter:image')
        if twitter_image:
            images.append({'type': 'twitter', 'url': self._resolve_url(twitter_image, parsed)})
        
        return images

    def _resolve_url(self, url, parsed):
        """Resolve relative URLs to absolute."""
        if url.startswith('//'):
            return f"{parsed.scheme}:{url}"
        elif url.startswith('/'):
            return f"{parsed.scheme}://{parsed.netloc}{url}"
        return url

    def _get_og_tags(self, soup):
        """Extract all Open Graph tags."""
        tags = {}
        for tag in soup.find_all('meta', property=re.compile(r'^og:')):
            prop = tag.get('property', '')
            content = tag.get('content', '')
            if prop and content:
                tags[prop] = unescape(content)
        return tags

    def _get_twitter_tags(self, soup):
        """Extract all Twitter Card tags."""
        tags = {}
        for tag in soup.find_all('meta', attrs={'name': re.compile(r'^twitter:')}):
            name = tag.get('name', '')
            content = tag.get('content', '')
            if name and content:
                tags[name] = unescape(content)
        return tags


def main():
    parser = argparse.ArgumentParser(
        description='Fetch and extract metadata from URLs'
    )
    parser.add_argument(
        'url', nargs='?', help='URL to fetch metadata from'
    )
    parser.add_argument(
        '--file', '-f', help='File containing URLs (one per line)'
    )
    parser.add_argument(
        '--json', '-j', action='store_true',
        help='Output as JSON'
    )
    parser.add_argument(
        '--quiet', '-q', action='store_true',
        help='Only show errors'
    )
    parser.add_argument(
        '--timeout', '-t', type=int, default=10,
        help='Request timeout in seconds (default: 10)'
    )
    
    args = parser.parse_args()
    
    if not args.url and not args.file:
        parser.print_help()
        sys.exit(1)
    
    fetcher = URLMetadataFetcher(timeout=args.timeout)
    
    urls = []
    if args.url:
        urls.append(args.url)
    if args.file:
        with open(args.file, 'r') as f:
            urls.extend([line.strip() for line in f if line.strip()])
    
    results = []
    for url in urls:
        metadata = fetcher.fetch(url)
        results.append(metadata)
        
        if not args.json and not args.quiet:
            _print_human(metadata)
        elif args.json:
            print(json.dumps(metadata, indent=2))
    
    if not args.json and not args.quiet and len(urls) > 1:
        print(f"\nProcessed {len(urls)} URLs")


def _print_human(metadata):
    """Print metadata in human-readable format."""
    if 'error' in metadata:
        print(f"\n❌ Error fetching {metadata['url']}: {metadata['error']}")
        return
    
    print(f"\n{'='*60}")
    print(f"📄 {metadata.get('title', 'No title')}")
    print(f"{'='*60}")
    print(f"🔗 URL: {metadata['url']}")
    
    if metadata.get('description'):
        print(f"\n📝 Description:")
        print(f"   {metadata['description'][:200]}{'...' if len(metadata.get('', '')) > 200 else ''}")
    
    if metadata.get('images'):
        print(f"\n🖼️  Images found: {len(metadata['images'])}")
        for img in metadata['images'][:3]:
            print(f"   [{img['type']}] {img['url']}")
    
    if metadata.get('og_tags'):
        og_count = len(metadata['og_tags'])
        print(f"\n📊 Open Graph tags: {og_count}")
    
    print()


if __name__ == '__main__':
    main()
