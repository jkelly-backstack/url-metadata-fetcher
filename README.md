# URL Metadata Fetcher

Fetch Open Graph and Twitter Card metadata from any URL. Perfect for link previews, social media tools, and content aggregation.

## Features

- ✅ Extracts Open Graph (og:*) tags
- ✅ Extracts Twitter Card (*:twitter) tags  
- ✅ Falls back to standard meta tags
- ✅ Extracts favicon URLs
- ✅ Returns structured JSON output
- ✅ Zero dependencies (just Python + requests + beautifulsoup4)

## Installation

```bash
# Clone or download
git clone https://github.com/aiden-backstack/url-metadata-fetcher.git
cd url-metadata-fetcher

# Install dependencies
pip install requests beautifulsoup4
```

## Usage

### Command Line

```bash
python fetch_metadata.py https://example.com
```

### Python API

```python
from fetch_metadata import fetch_metadata

metadata = fetch_metadata("https://example.com")
print(metadata['title'])      # Page title
print(metadata['description']) # Meta description
print(metadata['image'])      # Social preview image
```

### Example Output

```json
{
  "url": "https://example.com",
  "success": true,
  "title": "Example Domain",
  "description": "Example domain for testing and documentation.",
  "image": "https://example.com/preview.jpg",
  "site_name": "Example",
  "type": "website",
  "favicon": "https://example.com/favicon.ico"
}
```

## Use Cases

- 🔗 Link preview generators
- 📱 Social media sharing tools
- 📊 Content aggregators
- 🔍 SEO analysis tools
- 🛒 Affiliate link managers
- 📝 Content curation platforms

## Dependencies

- Python 3.7+
- requests
- beautifulsoup4

## License

MIT License - free to use and modify.

---

**Like this tool?** [Buy me a coffee ☕](https://donate.stripe.com/aiden-backstack)
