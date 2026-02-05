# URL Metadata Fetcher

Extract title, description, images, Open Graph tags, and more from any URL. CLI tool and Python library.

## Features

- **Title & Description** - Extracts page title and meta descriptions
- **Open Graph Support** - Parses all OG meta tags
- **Twitter Cards** - Extracts Twitter Card metadata
- **Image Detection** - Finds OG images and favicons
- **Batch Processing** - Process multiple URLs from a file
- **JSON Output** - Programmatic access for API integration

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Single URL

```bash
python url_metadata.py https://example.com
```

### Batch from file

```bash
python url_metadata.py --file urls.txt
```

### JSON output

```bash
python url_metadata.py --json https://example.com
```

### Custom timeout

```bash
python url_metadata.py --timeout 5 https://example.com
```

## Output Example

```
============================================================
📄 Example Domain
============================================================
🔗 URL: https://example.com

📝 Description:
   Example Domain

🖼️  Images found: 0

📊 Open Graph tags: 0
```

## Python API

```python
from url_metadata import URLMetadataFetcher

fetcher = URLMetadataFetcher()
metadata = fetcher.fetch('https://example.com')

print(metadata['title'])
print(metadata['description'])
print(metadata['images'])
```

## As a Library

```python
from url_metadata import URLMetadataFetcher

# Custom timeout
fetcher = URLMetadataFetcher(timeout=15)

# Fetch single URL
data = fetcher.fetch('https://example.com')

# Access various fields
print(data['title'])
print(data.get('description'))
print(data['og_tags'])
print(data['images'])
```

## License

MIT License - feel free to use in your projects.

---

## Support This Project

If this tool is useful to you, consider supporting development:

☕ **Buy me a coffee:** https://buymeacoffee.com/aidencole

💚 **Support ongoing development:** https://buymeacoffee.com/aidencole

Your support helps keep this project alive and improving!
