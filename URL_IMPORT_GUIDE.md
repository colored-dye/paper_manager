# URL Import Feature - Documentation

## Overview

The Academic Paper Manager now supports importing papers directly from URLs, automatically fetching metadata and optionally downloading PDFs. This feature supports multiple academic sources.

## Supported Sources

### 1. arXiv (https://arxiv.org)

**Supported URL formats:**
- Full URL: `https://arxiv.org/abs/1706.03762`
- PDF URL: `https://arxiv.org/pdf/1706.03762.pdf`
- arXiv ID only: `1706.03762`
- With version: `1706.03762v2`
- Prefix notation: `arXiv:1706.03762`

**Fetched metadata:**
- Title
- Authors (all)
- Year (publication date)
- Abstract
- PDF URL (automatic)
- arXiv URL

**Example:**
```
URL: https://arxiv.org/abs/1706.03762
→ Title: Attention Is All You Need
→ Authors: Vaswani, Ashish; Shazeer, Noam; Parmar, Niki; ...
→ Year: 2017
→ Abstract: The dominant sequence transduction models...
→ PDF: https://arxiv.org/pdf/1706.03762.pdf
```

### 2. OpenReview (https://openreview.net)

**Supported URL formats:**
- Forum URL: `https://openreview.net/forum?id=PAPER_ID`

**Fetched metadata:**
- Title
- Authors
- Year (from submission date)
- Abstract
- PDF URL (if available)

**Example:**
```
URL: https://openreview.net/forum?id=abcd1234
→ Title: Paper Title from OpenReview
→ Authors: Author1, Author2, Author3
→ Year: 2023
→ Abstract: Full abstract text...
```

### 3. Semantic Scholar (https://semanticscholar.org)

**Supported URL formats:**
- Paper URL: `https://semanticscholar.org/paper/PAPER_ID`

**Fetched metadata:**
- Title
- Authors
- Year
- Abstract
- DOI
- Citation data

**Example:**
```
URL: https://semanticscholar.org/paper/abc123...
→ Title: Research Paper Title
→ Authors: Author1, Author2
→ Year: 2022
→ DOI: 10.1234/example
```

### 4. General Web Pages

**Supports pages with meta tags:**
- Citation meta tags (Google Scholar format)
- Dublin Core meta tags
- Open Graph meta tags
- Twitter Card meta tags

**Fetched metadata:**
- Title (from citation_title, og:title, etc.)
- Authors (from citation_author, dc.creator, etc.)
- Year (from citation_publication_date, dc.date, etc.)
- Abstract/Description
- DOI (from citation_doi)
- PDF URL (from citation_pdf_url)

**Example:**
```
URL: https://example.com/paper.html
→ Extracts metadata from HTML meta tags
→ Works with most academic publisher sites
```

## Usage in TUI Application

### Method 1: Keyboard Shortcut

1. Press `i` to open the "Import from URL" dialog
2. Enter URL or arXiv ID
3. Choose:
   - **Import** - Import metadata only
   - **Import + Download PDF** - Import and download PDF
4. Paper is automatically added to library

### Method 2: From Code

```python
from paper_importer import PaperImporter
from paper_storage import Paper, PaperStorage

# Initialize
importer = PaperImporter()
storage = PaperStorage()

# Import paper
imported = importer.import_from_url("https://arxiv.org/abs/1706.03762")

if imported:
    # Create Paper object
    paper = Paper(
        id="",
        title=imported.title,
        authors=imported.authors,
        year=imported.year,
        abstract=imported.abstract,
        doi=imported.doi,
        url=imported.url,
        categories=[imported.source]
    )
    
    # Add to storage
    paper_id = storage.add_paper(paper)
    print(f"Added paper: {paper_id}")
```

## Features

### Automatic Source Detection

The importer automatically detects the source type:

```python
importer.import_from_url("https://arxiv.org/abs/1706.03762")  # → arXiv
importer.import_from_url("1706.03762")                        # → arXiv
importer.import_from_url("https://openreview.net/...")        # → OpenReview
importer.import_from_url("https://semanticscholar.org/...")   # → Semantic Scholar
importer.import_from_url("https://other-site.com/paper")      # → Web
```

### PDF Download

Optional PDF download for papers with available PDFs:

```python
# Download PDF during import
imported = importer.import_from_url(url)
if imported.pdf_url:
    importer.download_pdf(imported.pdf_url, "paper.pdf")
```

### Error Handling

The importer gracefully handles errors:
- Invalid URLs
- Network errors
- Missing metadata
- Unavailable PDFs

Returns `None` if import fails, allowing fallback to manual entry.

## Implementation Details

### arXiv API

Uses the arXiv API v1:
- Endpoint: `http://export.arxiv.org/api/query?id_list=ARXIV_ID`
- Returns XML with full metadata
- No authentication required
- Rate limits apply (3 seconds between requests recommended)

### OpenReview API

Uses the OpenReview API v1:
- Endpoint: `https://api.openreview.net/notes?id=PAPER_ID`
- Returns JSON with paper data
- Public papers accessible without authentication

### Semantic Scholar API

Uses the Semantic Scholar API v1:
- Endpoint: `https://api.semanticscholar.org/v1/paper/PAPER_ID`
- Returns JSON with rich metadata
- No authentication required for basic access
- Rate limits apply

### Web Scraping

For general web pages:
- Parses HTML meta tags
- Follows common academic meta tag conventions
- Supports multiple meta tag formats
- Extracts title, authors, year, abstract, DOI, PDF URL

## Advanced Usage

### Batch Import from URLs

```python
from paper_importer import PaperImporter
from paper_storage import PaperStorage, Paper

importer = PaperImporter()
storage = PaperStorage()

urls = [
    "https://arxiv.org/abs/1706.03762",
    "https://arxiv.org/abs/1810.04805",
    "2103.14030",  # Just arXiv ID
]

for url in urls:
    imported = importer.import_from_url(url)
    if imported:
        paper = Paper(
            id="",
            title=imported.title,
            authors=imported.authors,
            year=imported.year,
            abstract=imported.abstract,
            url=imported.url,
            categories=["Imported", imported.source]
        )
        paper_id = storage.add_paper(paper)
        print(f"✓ Imported: {paper.title}")
    else:
        print(f"✗ Failed: {url}")
```

### Custom Import with Validation

```python
def import_with_validation(url: str):
    importer = PaperImporter()
    imported = importer.import_from_url(url)
    
    if not imported:
        return None
    
    # Validate required fields
    if not imported.title:
        print("Missing title")
        return None
    
    if not imported.authors or len(imported.authors) == 0:
        print("Missing authors")
        return None
    
    # Additional validation
    if imported.year < 1900 or imported.year > 2030:
        print("Invalid year")
        return None
    
    return imported
```

### Download PDFs Separately

```python
from paper_storage import PaperStorage
from paper_importer import PaperImporter

storage = PaperStorage()
importer = PaperImporter()

# Get all papers without PDFs
for paper in storage.get_all_papers():
    if not paper.pdf_filename and paper.url:
        # Try to get PDF URL
        if "arxiv.org" in paper.url:
            # Extract arXiv ID and construct PDF URL
            import re
            match = re.search(r'(\d{4}\.\d{4,5})', paper.url)
            if match:
                arxiv_id = match.group(1)
                pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
                
                # Download
                pdf_path = f"/tmp/{paper.id}.pdf"
                if importer.download_pdf(pdf_url, pdf_path):
                    # Update paper with PDF
                    storage.add_paper(paper, pdf_path)
                    print(f"✓ Downloaded PDF for: {paper.title}")
```

## Troubleshooting

### Common Issues

1. **Import fails for valid URL**
   - Check internet connection
   - Verify URL is correct
   - Check if source is accessible
   - Try again (may be temporary API issue)

2. **Missing metadata**
   - Some sources may not provide all fields
   - Year defaults to current year if not found
   - Authors default to ["Unknown"] if not found

3. **PDF download fails**
   - PDF may not be publicly available
   - Check PDF URL is valid
   - Some papers require authentication

4. **Rate limiting**
   - arXiv: Wait 3 seconds between requests
   - Semantic Scholar: Respect rate limits
   - Use delays in batch imports

### Error Messages

- `"Failed to import paper"` - URL invalid or source inaccessible
- `"Could not download PDF"` - PDF URL invalid or not accessible
- `"Missing required fields"` - Title or year not found

## Best Practices

1. **Always validate URLs** before importing
2. **Handle import failures** gracefully
3. **Use delays** in batch imports (rate limiting)
4. **Check metadata** after import (may need manual fixes)
5. **Download PDFs separately** if import is slow
6. **Keep fallback** to manual entry
7. **Log failed imports** for later review

## Future Enhancements

Potential improvements:
- DOI-based import (use CrossRef API)
- PubMed import support
- IEEE Xplore support
- ACM Digital Library support
- Google Scholar export parsing
- BibTeX file import
- RIS format import
- Automatic PDF OCR for text extraction
- Bulk import from reference lists

## API Limitations

### arXiv
- 3 seconds between requests recommended
- No authentication required
- Full metadata available
- PDFs freely accessible

### OpenReview
- Public papers only
- No authentication for public access
- Some papers may be restricted

### Semantic Scholar
- Rate limits apply
- Free tier available
- Rich citation data
- Not all papers indexed

### General Web
- Depends on site's meta tags
- May require JavaScript (not supported)
- Authentication may be required
- Publisher restrictions apply

## Examples

### Import and Categorize

```python
url = "https://arxiv.org/abs/1706.03762"
imported = importer.import_from_url(url)

if imported:
    paper = Paper(
        id="",
        title=imported.title,
        authors=imported.authors,
        year=imported.year,
        abstract=imported.abstract,
        url=imported.url,
        categories=["NLP", "Transformers", "Important"],
        flags=["foundational", "must-read"]
    )
    storage.add_paper(paper)
```

### Import with Notes

```python
imported = importer.import_from_url(url)

if imported:
    paper = Paper(
        id="",
        title=imported.title,
        authors=imported.authors,
        year=imported.year,
        abstract=imported.abstract,
        url=imported.url,
        notes=f"Imported from {imported.source}. Key innovation: ..."
    )
    storage.add_paper(paper)
```

## Summary

The URL import feature provides:
- ✅ Support for multiple academic sources
- ✅ Automatic metadata extraction
- ✅ Optional PDF download
- ✅ Source detection
- ✅ Error handling
- ✅ Easy integration with TUI
- ✅ Batch import capability
- ✅ Extensible architecture

This makes building your paper library faster and more convenient!
