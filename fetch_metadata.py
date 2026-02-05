#!/usr/bin/env python3
"""
URL Metadata Fetcher
Fetches Open Graph and Twitter Card metadata from any URL.
"""

import json
import sys
import requests
from bs4 import BeautifulSoup
from urllib.parse import urlparse


def fetch_metadata(url: str) -> dict:
    """
    Fetch and extract metadata from a URL.
    
    Args:
        url: The URL to fetch metadata from
        
    Returns:
        Dictionary containing extracted metadata
    """
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
    }
    
    result = {
        'url': url,
        'success': False,
        'title': None,
        'description': None,
        'image': None,
        'site_name': None,
        'type': None,
        'favicon': None,
        'error': None
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        result['success'] = True
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Open Graph tags
        og_title = soup.find('meta', property='og:title')
        og_desc = soup.find('meta', property='og:description')
        og_image = soup.find('meta', property='og:image')
        og_url = soup.find('meta', property='og:url')
        og_site = soup.find('meta', property='og:site_name')
        og_type = soup.find('meta', property='og:type')
        
        # Twitter Card tags
        twitter_title = soup.find('meta', attrs={'name': 'twitter:title'})
        twitter_desc = soup.find('meta', attrs={'name': 'twitter:description'})
        twitter_image = soup.find('meta', attrs={'name': 'twitter:image'})
        
        # Regular meta tags (fallback)
        meta_title = soup.find('title')
        meta_desc = soup.find('meta', attrs={'name': 'description'})
        
        # Extract values with priority: OG > Twitter > Meta
        result['title'] = (
            og_title.get('content') if og_title else
            twitter_title.get('content') if twitter_title else
            meta_title.text if meta_title else
            None
        )
        
        result['description'] = (
            og_desc.get('content') if og_desc else
            twitter_desc.get('content') if twitter_desc else
            meta_desc.get('content') if meta_desc else
            None
        )
        
        result['image'] = (
            og_image.get('content') if og_image else
            twitter_image.get('content') if twitter_image else
            None
        )
        
        result['site_name'] = og_site.get('content') if og_site else urlparse(url).netloc
        result['type'] = og_type.get('content') if og_type else 'website'
        
        # Favicon
        favicon = soup.find('link', rel='icon') or soup.find('link', rel='shortcut icon')
        if favicon:
            favicon_href = favicon.get('href')
            if favicon_href:
                if favicon_href.startswith('/'):
                    result['favicon'] = f"{urlparse(url).scheme}://{urlparse(url).netloc}{favicon_href}"
                else:
                    result['favicon'] = favicon_href
        
        # Clean up text fields
        if result['title']:
            result['title'] = result['title'].strip()
        if result['description']:
            result['description'] = result['description'].strip()[:500]  # Limit length
        
    except requests.exceptions.RequestException as e:
        result['error'] = str(e)
    
    return result


def main():
    """CLI entry point."""
    if len(sys.argv) < 2:
        print("Usage: python fetch_metadata.py <url>")
        print("Example: python fetch_metadata.py https://example.com")
        sys.exit(1)
    
    url = sys.argv[1]
    metadata = fetch_metadata(url)
    print(json.dumps(metadata, indent=2))


if __name__ == '__main__':
    main()
