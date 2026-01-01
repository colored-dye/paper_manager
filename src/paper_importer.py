"""
Paper import module - Fetch paper metadata from URLs
Supports: arXiv, OpenReview, Semantic Scholar, and general web pages
"""

import re
import json
from typing import Optional, Dict, Any
from dataclasses import dataclass
import urllib.request
import urllib.parse
from html.parser import HTMLParser


@dataclass
class ImportedPaper:
    """Container for imported paper data"""
    title: str
    authors: list
    year: int
    abstract: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None
    pdf_url: Optional[str] = None
    source: str = "unknown"


class HTMLMetaParser(HTMLParser):
    """Parse HTML meta tags for paper metadata"""
    
    def __init__(self):
        super().__init__()
        self.meta_tags = {}
        
    def handle_starttag(self, tag, attrs):
        if tag == "meta":
            attrs_dict = dict(attrs)
            name = attrs_dict.get("name") or attrs_dict.get("property")
            content = attrs_dict.get("content")
            if name and content:
                self.meta_tags[name] = content


class PaperImporter:
    """Import papers from various sources"""
    
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Academic Paper Manager)'
        }
    
    def import_from_url(self, url: str) -> Optional[ImportedPaper]:
        """Import paper from URL - auto-detect source"""
        url = url.strip()
        
        # Detect source
        if "arxiv.org" in url:
            return self.import_from_arxiv(url)
        elif "openreview.net" in url:
            return self.import_from_openreview(url)
        elif "semanticscholar.org" in url:
            return self.import_from_semantic_scholar(url)
        else:
            return self.import_from_webpage(url)
    
    def import_from_arxiv(self, url: str) -> Optional[ImportedPaper]:
        """Import from arXiv URL or ID"""
        # Extract arXiv ID
        arxiv_id = None
        
        # Match patterns like: 2103.12345, 2103.12345v2, arXiv:2103.12345
        patterns = [
            r'arxiv\.org/abs/(\d{4}\.\d{4,5}(?:v\d+)?)',
            r'arxiv\.org/pdf/(\d{4}\.\d{4,5}(?:v\d+)?)',
            r'arXiv:(\d{4}\.\d{4,5}(?:v\d+)?)',
            r'^(\d{4}\.\d{4,5}(?:v\d+)?)$'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, url)
            if match:
                arxiv_id = match.group(1)
                break
        
        if not arxiv_id:
            return None
        
        # Remove version suffix for API call
        arxiv_id_clean = re.sub(r'v\d+$', '', arxiv_id)
        
        # Fetch from arXiv API
        try:
            api_url = f"http://export.arxiv.org/api/query?id_list={arxiv_id_clean}"
            req = urllib.request.Request(api_url, headers=self.headers)
            
            with urllib.request.urlopen(req, timeout=10) as response:
                xml_data = response.read().decode('utf-8')
            
            # Parse XML (simple parsing for arXiv API)
            title = self._extract_xml_tag(xml_data, 'title')
            summary = self._extract_xml_tag(xml_data, 'summary')
            published = self._extract_xml_tag(xml_data, 'published')
            
            # Extract authors
            authors = []
            author_blocks = re.findall(r'<author>.*?<name>(.*?)</name>.*?</author>', xml_data, re.DOTALL)
            authors = [author.strip() for author in author_blocks]
            
            # Extract year
            year = None
            if published:
                year_match = re.search(r'(\d{4})', published)
                if year_match:
                    year = int(year_match.group(1))
            
            # Clean up title and abstract
            if title:
                title = re.sub(r'\s+', ' ', title).strip()
            if summary:
                summary = re.sub(r'\s+', ' ', summary).strip()
            
            if not title or not authors or not year:
                return None
            
            return ImportedPaper(
                title=title,
                authors=authors,
                year=year,
                abstract=summary,
                url=f"https://arxiv.org/abs/{arxiv_id}",
                pdf_url=f"https://arxiv.org/pdf/{arxiv_id}.pdf",
                source="arXiv"
            )
            
        except Exception as e:
            print(f"Error importing from arXiv: {e}")
            return None
    
    def import_from_openreview(self, url: str) -> Optional[ImportedPaper]:
        """Import from OpenReview URL"""
        # Extract paper ID from URL
        match = re.search(r'forum\?id=([^&]+)', url)
        if not match:
            return None
        
        paper_id = match.group(1)
        
        try:
            # Fetch from OpenReview API
            api_url = f"https://api.openreview.net/notes?id={paper_id}"
            req = urllib.request.Request(api_url, headers=self.headers)
            
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
            
            if not data.get('notes'):
                return None
            
            note = data['notes'][0]
            content = note.get('content', {})
            
            title = content.get('title')
            abstract = content.get('abstract')
            authors_list = content.get('authors', [])
            
            # Extract year from creation date
            year = None
            if note.get('cdate'):
                import datetime
                timestamp = note['cdate'] / 1000  # Convert from milliseconds
                year = datetime.datetime.fromtimestamp(timestamp).year
            
            if not title or not authors_list or not year:
                return None
            
            return ImportedPaper(
                title=title,
                authors=authors_list,
                year=year,
                abstract=abstract,
                url=url,
                pdf_url=content.get('pdf'),
                source="OpenReview"
            )
            
        except Exception as e:
            print(f"Error importing from OpenReview: {e}")
            return None
    
    def import_from_semantic_scholar(self, url: str) -> Optional[ImportedPaper]:
        """Import from Semantic Scholar URL"""
        # Extract paper ID or DOI
        paper_id = None
        
        # Try to extract paper ID from URL
        match = re.search(r'paper/([a-f0-9]+)', url)
        if match:
            paper_id = match.group(1)
        
        if not paper_id:
            return None
        
        try:
            # Fetch from Semantic Scholar API
            api_url = f"https://api.semanticscholar.org/v1/paper/{paper_id}"
            req = urllib.request.Request(api_url, headers=self.headers)
            
            with urllib.request.urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode('utf-8'))
            
            title = data.get('title')
            abstract = data.get('abstract')
            authors_data = data.get('authors', [])
            year = data.get('year')
            doi = data.get('doi')
            
            authors = [author.get('name') for author in authors_data if author.get('name')]
            
            if not title or not authors or not year:
                return None
            
            return ImportedPaper(
                title=title,
                authors=authors,
                year=year,
                abstract=abstract,
                doi=doi,
                url=url,
                source="Semantic Scholar"
            )
            
        except Exception as e:
            print(f"Error importing from Semantic Scholar: {e}")
            return None
    
    def import_from_webpage(self, url: str) -> Optional[ImportedPaper]:
        """Import from general webpage using meta tags"""
        try:
            req = urllib.request.Request(url, headers=self.headers)
            
            with urllib.request.urlopen(req, timeout=10) as response:
                html = response.read().decode('utf-8', errors='ignore')
            
            # Parse HTML meta tags
            parser = HTMLMetaParser()
            parser.feed(html)
            meta = parser.meta_tags
            
            # Try to extract metadata from common meta tag patterns
            title = (
                meta.get('citation_title') or
                meta.get('dc.title') or
                meta.get('og:title') or
                meta.get('twitter:title')
            )
            
            abstract = (
                meta.get('citation_abstract') or
                meta.get('dc.description') or
                meta.get('og:description') or
                meta.get('twitter:description') or
                meta.get('description')
            )
            
            # Extract authors
            authors = []
            author_tags = ['citation_author', 'dc.creator', 'author']
            for tag in author_tags:
                # Some sites use multiple meta tags for multiple authors
                for key, value in meta.items():
                    if tag in key.lower():
                        authors.append(value)
            
            # If no authors found in meta tags, try to find in HTML
            if not authors:
                author_patterns = [
                    r'<meta name="citation_author" content="([^"]+)"',
                    r'<meta name="author" content="([^"]+)"'
                ]
                for pattern in author_patterns:
                    found = re.findall(pattern, html, re.IGNORECASE)
                    if found:
                        authors.extend(found)
                        break
            
            # Extract year
            year = None
            year_value = (
                meta.get('citation_publication_date') or
                meta.get('citation_year') or
                meta.get('dc.date')
            )
            
            if year_value:
                year_match = re.search(r'(\d{4})', year_value)
                if year_match:
                    year = int(year_match.group(1))
            
            # Extract DOI
            doi = meta.get('citation_doi') or meta.get('dc.identifier.doi')
            
            # Extract PDF URL
            pdf_url = meta.get('citation_pdf_url')
            
            # Clean up data
            if title:
                title = re.sub(r'\s+', ' ', title).strip()
                # Remove common suffixes
                title = re.sub(r'\s*[-|]\s*[^-|]+$', '', title)
            
            if abstract:
                abstract = re.sub(r'\s+', ' ', abstract).strip()
            
            # Require at minimum title and year
            if not title:
                return None
            
            # Use current year if not found
            if not year:
                import datetime
                year = datetime.datetime.now().year
            
            # If no authors found, use "Unknown"
            if not authors:
                authors = ["Unknown"]
            
            return ImportedPaper(
                title=title,
                authors=authors,
                year=year,
                abstract=abstract,
                doi=doi,
                url=url,
                pdf_url=pdf_url,
                source="Web"
            )
            
        except Exception as e:
            print(f"Error importing from webpage: {e}")
            return None
    
    def download_pdf(self, pdf_url: str, output_path: str) -> bool:
        """Download PDF from URL"""
        try:
            req = urllib.request.Request(pdf_url, headers=self.headers)
            
            with urllib.request.urlopen(req, timeout=30) as response:
                with open(output_path, 'wb') as f:
                    f.write(response.read())
            
            return True
        except Exception as e:
            print(f"Error downloading PDF: {e}")
            return False
    
    def _extract_xml_tag(self, xml: str, tag: str) -> Optional[str]:
        """Extract content from XML tag"""
        pattern = f'<{tag}>(.*?)</{tag}>'
        match = re.search(pattern, xml, re.DOTALL)
        if match:
            return match.group(1).strip()
        return None


# Example usage
if __name__ == "__main__":
    importer = PaperImporter()
    
    # Test URLs
    test_urls = [
        "https://arxiv.org/abs/1706.03762",  # Attention Is All You Need
        "2103.14030",  # Just arXiv ID
        "https://openreview.net/forum?id=abcd1234",  # OpenReview (example)
    ]
    
    for url in test_urls:
        print(f"\nTesting: {url}")
        paper = importer.import_from_url(url)
        if paper:
            print(f"✓ Title: {paper.title}")
            print(f"  Authors: {', '.join(paper.authors[:3])}")
            print(f"  Year: {paper.year}")
            print(f"  Source: {paper.source}")
        else:
            print("✗ Failed to import")
