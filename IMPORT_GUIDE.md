# Import from URL Feature Guide

## Overview

The Academic Paper Manager now supports importing papers directly from URLs! Just press `i` in the main application, paste a URL, and the metadata will be automatically fetched and the PDF downloaded.

## Supported Sources

### 1. arXiv
The most popular preprint repository for physics, mathematics, computer science, and more.

**Supported URL formats:**
- `https://arxiv.org/abs/1706.03762`
- `https://arxiv.org/pdf/1706.03762.pdf`
- `http://arxiv.org/abs/2103.14030`

**What gets imported:**
- ✓ Title
- ✓ Authors (all)
- ✓ Year
- ✓ Abstract
- ✓ DOI (if available)
- ✓ arXiv URL
- ✓ PDF (automatically downloaded)

**Example:**
```
URL: https://arxiv.org/abs/1706.03762
Result: "Attention Is All You Need" by Vaswani et al. (2017)
```

### 2. OpenReview
Popular platform for machine learning conference submissions (NeurIPS, ICLR, etc.)

**Supported URL formats:**
- `https://openreview.net/forum?id=XXXXX`
- `https://openreview.net/pdf?id=XXXXX`

**What gets imported:**
- ✓ Title
- ✓ Authors
- ✓ Year (from submission date)
- ✓ Abstract
- ✓ OpenReview URL
- ✓ PDF (automatically downloaded)

**Example:**
```
URL: https://openreview.net/forum?id=rJXMpikCZ
Result: Paper from ICLR conference
```

### 3. Semantic Scholar
Academic search engine with comprehensive metadata.

**Supported URL formats:**
- `https://www.semanticscholar.org/paper/XXXXX`
- Paper ID directly

**What gets imported:**
- ✓ Title
- ✓ Authors
- ✓ Year
- ✓ Abstract
- ✓ DOI
- ✓ Semantic Scholar URL
- ✓ PDF (if open access available)

**Example:**
```
URL: https://www.semanticscholar.org/paper/Attention-is-All-you-Need-Vaswani-Shazeer/204e3073870fae3d05bcbc2f6a8e263d9b72e776
Result: Full metadata with DOI
```

### 4. DOI (Digital Object Identifier)
Universal identifier for academic publications, uses CrossRef API.

**Supported format:**
- `10.1234/example.doi`
- `https://doi.org/10.1234/example.doi`

**What gets imported:**
- ✓ Title
- ✓ Authors
- ✓ Year
- ✓ Abstract (if available)
- ✓ DOI
- ✓ Publisher URL

**Example:**
```
DOI: 10.48550/arXiv.1706.03762
Result: Metadata from CrossRef database
```

### 5. Generic Web Pages
For papers on institutional websites, personal pages, etc.

**Works with pages that have:**
- HTML meta tags (Open Graph, citation_* tags)
- Standard academic page structure

**What gets imported:**
- ✓ Title (from meta tags or page title)
- ✓ Authors (from citation_author tags)
- ✓ Year (from citation_publication_date)
- ✓ Abstract (from meta description)
- ✓ DOI (from citation_doi tag)
- ✓ PDF URL (from citation_pdf_url tag)

**Example:**
```
URL: https://example.edu/papers/paper.html
Result: Extracts metadata from HTML tags
```

## How to Use

### In the TUI Application

1. **Start the app:**
   ```bash
   python main.py
   ```

2. **Press `i` key** to open "Import from URL" dialog

3. **Enter URL or DOI:**
   - Full URL: `https://arxiv.org/abs/1706.03762`
   - Or just DOI: `10.48550/arXiv.1706.03762`

4. **Click "Fetch Metadata"**

5. **Wait for import:**
   - Fetching metadata... ⏳
   - Found: [Paper Title]
   - Downloading PDF... ⏳
   - ✓ PDF downloaded
   - Paper imported successfully!

6. **Done!** The paper appears in your library with:
   - All metadata filled in
   - PDF ready to view
   - Source tagged as category

### From Command Line

You can also import papers using a script:

```python
from paper_storage import Paper, PaperStorage
from paper_fetcher import PaperFetcher

storage = PaperStorage()
fetcher = PaperFetcher()

# Fetch from URL
fetched = fetcher.fetch_from_url("https://arxiv.org/abs/1706.03762")

if fetched:
    # Download PDF
    pdf_path = "temp_paper.pdf"
    if fetched.pdf_url:
        fetcher.download_pdf(fetched.pdf_url, pdf_path)
    
    # Create paper
    paper = Paper(
        id="",
        title=fetched.title,
        authors=fetched.authors,
        year=fetched.year,
        abstract=fetched.abstract,
        doi=fetched.doi,
        url=fetched.url,
        categories=[fetched.source]
    )
    
    # Add to library
    storage.add_paper(paper, pdf_path)
```

## Features

### Automatic Metadata Extraction
- Automatically detects source from URL
- Uses official APIs when available (arXiv, OpenReview, Semantic Scholar)
- Falls back to web scraping for generic pages

### PDF Download
- Automatically downloads PDFs when available
- Compresses and stores in library
- Cleans up temporary files

### Source Tracking
- Automatically tags papers with their source
- Filter by source: arXiv, OpenReview, Semantic Scholar, etc.

### Error Handling
- Clear error messages if URL is invalid
- Graceful fallback if metadata incomplete
- Network error handling

## Tips & Tricks

### Quick Import
1. Copy URL from browser
2. Open app
3. Press `i`
4. Paste URL
5. Hit Enter
6. Done in seconds!

### Batch Import
For importing multiple papers:

```python
from paper_storage import PaperStorage
from paper_fetcher import PaperFetcher

storage = PaperStorage()
fetcher = PaperFetcher()

urls = [
    "https://arxiv.org/abs/1706.03762",
    "https://arxiv.org/abs/1810.04805",
    "10.1109/CVPR.2016.90"
]

for url in urls:
    fetched = fetcher.fetch_from_url(url)
    if fetched:
        paper = Paper(
            id="",
            title=fetched.title,
            authors=fetched.authors,
            year=fetched.year,
            abstract=fetched.abstract,
            doi=fetched.doi,
            url=fetched.url
        )
        
        pdf_path = None
        if fetched.pdf_url:
            pdf_path = f"temp_{fetched.title[:20]}.pdf"
            fetcher.download_pdf(fetched.pdf_url, pdf_path)
        
        storage.add_paper(paper, pdf_path)
        print(f"✓ Imported: {fetched.title[:50]}")
```

### Finding Papers
- **arXiv**: Search on arxiv.org, copy URL from abstract page
- **OpenReview**: Browse conferences, click paper, copy URL
- **Semantic Scholar**: Search paper, copy URL from result
- **DOI**: Usually found in paper PDF or publisher page

## Common Issues

### "Failed to fetch metadata"
- Check if URL is correct and complete
- Verify internet connection
- Some sites may block automated access
- Try using DOI instead of URL

### "Could not download PDF"
- Paper might not be open access
- PDF URL might be broken
- Some publishers restrict downloads
- You can manually download and add later

### Missing metadata
- Some sources provide limited metadata
- You can edit the paper after import to add missing fields
- Generic web pages may have incomplete data

## API Sources

The fetcher uses these official APIs:
- **arXiv API**: `export.arxiv.org/api/query`
- **OpenReview API**: `api.openreview.net/notes`
- **Semantic Scholar API**: `api.semanticscholar.org/graph/v1`
- **CrossRef API**: `api.crossref.org/works`

For generic web pages, it parses HTML meta tags.

## Privacy & Ethics

- All requests use respectful rate limiting
- User-Agent identifies as a legitimate browser
- No authentication or login required
- Only public metadata is accessed
- Respects robots.txt and API terms

## Future Enhancements

Possible improvements:
- PubMed support
- IEEE Xplore integration
- ACM Digital Library support
- Google Scholar parsing
- Batch URL import from file
- Citation graph from references
- Auto-update metadata

## Examples

### Example 1: Import from arXiv
```
Press 'i' in app
Enter: https://arxiv.org/abs/1706.03762
Result: "Attention Is All You Need" 
        Vaswani et al. (2017)
        PDF: ✓ Downloaded
```

### Example 2: Import from DOI
```
Press 'i' in app
Enter: 10.18653/v1/N19-1423
Result: "BERT: Pre-training..." 
        Devlin et al. (2019)
        PDF: May not be available
```

### Example 3: Import from Semantic Scholar
```
Press 'i' in app
Enter: https://www.semanticscholar.org/paper/...
Result: Full metadata
        Open access PDF if available
```

## Summary

The Import from URL feature makes adding papers to your library effortless:

1. ✅ **One-click import** - Just paste URL
2. ✅ **Automatic metadata** - No manual entry
3. ✅ **PDF download** - Automatically fetched
4. ✅ **Multiple sources** - arXiv, OpenReview, etc.
5. ✅ **Smart detection** - Recognizes source automatically

Press `i` and start building your library! 📚
