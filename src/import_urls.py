#!/usr/bin/env python3
"""
Example script for importing papers from URLs
Demonstrates the URL import functionality
"""

from paper_storage import Paper, PaperStorage
from paper_fetcher import PaperFetcher
import sys
import os
import tempfile


def import_single_url(url: str):
    """Import a single paper from URL"""
    storage = PaperStorage()
    fetcher = PaperFetcher()
    
    print(f"Fetching metadata from: {url}")
    
    # Detect if it's a DOI
    if url.startswith("10.") and "/" in url:
        fetched = fetcher.fetch_from_doi(url)
    else:
        fetched = fetcher.fetch_from_url(url)
    
    if not fetched:
        print("❌ Failed to fetch metadata")
        return False
    
    print(f"✓ Found: {fetched.title}")
    print(f"  Authors: {', '.join(fetched.authors[:3])}")
    if len(fetched.authors) > 3:
        print(f"           et al.")
    print(f"  Year: {fetched.year}")
    print(f"  Source: {fetched.source}")
    
    # Download PDF if available
    pdf_path = None
    if fetched.pdf_url:
        print(f"  Downloading PDF...")
        
        temp_dir = tempfile.gettempdir()
        pdf_path = os.path.join(temp_dir, f"paper_{fetched.year}.pdf")
        
        if fetcher.download_pdf(fetched.pdf_url, pdf_path):
            print(f"  ✓ PDF downloaded")
        else:
            pdf_path = None
            print(f"  ⚠ Could not download PDF")
    
    # Create paper object
    paper = Paper(
        id="",
        title=fetched.title,
        authors=fetched.authors,
        year=fetched.year,
        doi=fetched.doi,
        url=fetched.url,
        abstract=fetched.abstract,
        categories=[fetched.source] if fetched.source else [],
        bibtex=fetched.bibtex
    )
    
    # Add to storage
    paper_id = storage.add_paper(paper, pdf_path)
    print(f"✓ Paper added with ID: {paper_id}")
    
    # Clean up temp PDF
    if pdf_path and os.path.exists(pdf_path):
        try:
            os.remove(pdf_path)
        except:
            pass
    
    return True


def import_from_list(urls: list):
    """Import multiple papers from a list of URLs"""
    storage = PaperStorage()
    fetcher = PaperFetcher()
    
    print(f"Importing {len(urls)} papers...\n")
    
    success_count = 0
    
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}] Processing: {url}")
        
        # Detect if it's a DOI
        if url.startswith("10.") and "/" in url:
            fetched = fetcher.fetch_from_doi(url)
        else:
            fetched = fetcher.fetch_from_url(url)
        
        if not fetched:
            print("  ❌ Failed to fetch\n")
            continue
        
        print(f"  ✓ {fetched.title[:60]}")
        
        # Download PDF if available
        pdf_path = None
        if fetched.pdf_url:
            temp_dir = tempfile.gettempdir()
            pdf_path = os.path.join(temp_dir, f"paper_{i}.pdf")
            
            if fetcher.download_pdf(fetched.pdf_url, pdf_path):
                print(f"  ✓ PDF downloaded")
            else:
                pdf_path = None
        
        # Create paper
        paper = Paper(
            id="",
            title=fetched.title,
            authors=fetched.authors,
            year=fetched.year,
            doi=fetched.doi,
            url=fetched.url,
            abstract=fetched.abstract,
            categories=[fetched.source] if fetched.source else []
        )
        
        # Add to storage
        storage.add_paper(paper, pdf_path)
        
        # Clean up
        if pdf_path and os.path.exists(pdf_path):
            try:
                os.remove(pdf_path)
            except:
                pass
        
        success_count += 1
        print()
    
    print(f"\n✓ Successfully imported {success_count}/{len(urls)} papers")
    print(f"Total papers in library: {len(storage.papers)}")


def import_from_file(filename: str):
    """Import papers from a text file with one URL per line"""
    try:
        with open(filename, 'r') as f:
            urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
        
        print(f"Found {len(urls)} URLs in {filename}")
        import_from_list(urls)
        
    except FileNotFoundError:
        print(f"Error: File '{filename}' not found")
    except Exception as e:
        print(f"Error reading file: {e}")


# Example URLs for testing
EXAMPLE_URLS = [
    "https://arxiv.org/abs/1706.03762",  # Attention Is All You Need
    "https://arxiv.org/abs/1810.04805",  # BERT
    "https://arxiv.org/abs/1512.03385",  # ResNet
]


def main():
    if len(sys.argv) < 2:
        print("Paper Import from URL")
        print("\nUsage:")
        print("  python import_urls.py <url>         - Import single paper")
        print("  python import_urls.py <file.txt>    - Import from file")
        print("  python import_urls.py --demo        - Import example papers")
        print("\nSupported sources:")
        print("  - arXiv: https://arxiv.org/abs/XXXXX")
        print("  - OpenReview: https://openreview.net/forum?id=XXXXX")
        print("  - Semantic Scholar: https://semanticscholar.org/paper/...")
        print("  - DOI: 10.XXXX/...")
        print("  - Web pages with meta tags")
        print("\nExample:")
        print("  python import_urls.py https://arxiv.org/abs/1706.03762")
        return
    
    arg = sys.argv[1]
    
    if arg == "--demo":
        print("Importing example papers...")
        import_from_list(EXAMPLE_URLS)
    elif arg.startswith("http://") or arg.startswith("https://") or (arg.startswith("10.") and "/" in arg):
        # It's a URL or DOI
        import_single_url(arg)
    elif arg.endswith(".txt"):
        # It's a file
        import_from_file(arg)
    else:
        print(f"Invalid input: {arg}")
        print("Run without arguments for usage help")


if __name__ == "__main__":
    main()
