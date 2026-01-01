"""
Paper metadata fetcher from various sources
Supports: arXiv, OpenReview, Semantic Scholar, and generic web pages
"""

import re
import requests
from typing import Optional, Dict, List
from dataclasses import dataclass
import json
from bs4 import BeautifulSoup


@dataclass
class FetchedPaper:
    """Data class for fetched paper metadata"""
    title: str
    authors: List[str]
    year: int
    abstract: Optional[str] = None
    doi: Optional[str] = None
    url: Optional[str] = None
    pdf_url: Optional[str] = None
    source: Optional[str] = None
    bibtex: Optional[str] = None


class PaperFetcher:
    """Fetch paper metadata from various sources"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36'
        })
    
    def fetch_from_url(self, url: str) -> Optional[FetchedPaper]:
        """
        Fetch paper metadata from URL
        Automatically detects source and uses appropriate parser
        """
        url = url.strip()
        
        # Detect source
        if 'arxiv.org' in url:
            return self.fetch_from_arxiv(url)
        elif 'openreview.net' in url:
            return self.fetch_from_openreview(url)
        elif 'semanticscholar.org' in url or 'api.semanticscholar.org' in url:
            return self.fetch_from_semantic_scholar(url)
        else:
            return self.fetch_from_webpage(url)
    
    def fetch_from_arxiv(self, url: str) -> Optional[FetchedPaper]:
        """
        Fetch paper metadata from arXiv
        Supports URLs like:
        - https://arxiv.org/abs/1706.03762
        - https://arxiv.org/pdf/1706.03762.pdf
        """
        try:
            # Extract arXiv ID
            arxiv_id_match = re.search(r'arxiv\.org/(?:abs|pdf)/([0-9]+\.[0-9]+)', url)
            if not arxiv_id_match:
                return None
            
            arxiv_id = arxiv_id_match.group(1)
            
            # Use arXiv API
            api_url = f"http://export.arxiv.org/api/query?id_list={arxiv_id}"
            response = self.session.get(api_url)
            response.raise_for_status()
            
            # Parse XML response
            from xml.etree import ElementTree as ET
            root = ET.fromstring(response.content)
            
            # Define namespace
            ns = {'atom': 'http://www.w3.org/2005/Atom'}
            
            # Find entry
            entry = root.find('atom:entry', ns)
            if entry is None:
                return None
            
            # Extract metadata
            title = entry.find('atom:title', ns).text.strip().replace('\n', ' ')
            abstract = entry.find('atom:summary', ns).text.strip()
            
            # Extract authors
            authors = []
            for author in entry.findall('atom:author', ns):
                name = author.find('atom:name', ns).text
                authors.append(name)
            
            # Extract publication date
            published = entry.find('atom:published', ns).text
            year = int(published.split('-')[0])
            
            # Get DOI if available
            doi = None
            doi_elem = entry.find('atom:doi', ns)
            if doi_elem is not None:
                doi = doi_elem.text
            
            # URLs
            abs_url = f"https://arxiv.org/abs/{arxiv_id}"
            pdf_url = f"https://arxiv.org/pdf/{arxiv_id}.pdf"
            
            return FetchedPaper(
                title=title,
                authors=authors,
                year=year,
                abstract=abstract,
                doi=doi,
                url=abs_url,
                pdf_url=pdf_url,
                source="arXiv"
            )
            
        except Exception as e:
            print(f"Error fetching from arXiv: {e}")
            return None
    
    def fetch_from_openreview(self, url: str) -> Optional[FetchedPaper]:
        """
        Fetch paper metadata from OpenReview
        Supports URLs like:
        - https://openreview.net/forum?id=XXXXX
        - https://openreview.net/pdf?id=XXXXX
        """
        try:
            # Extract paper ID
            paper_id_match = re.search(r'[?&]id=([^&]+)', url)
            if not paper_id_match:
                return None
            
            paper_id = paper_id_match.group(1)
            
            # Try the newer API v2 endpoint first
            api_url = f"https://api2.openreview.net/notes?id={paper_id}"
            response = self.session.get(api_url, timeout=10)
            
            # If v2 fails, try v1
            if response.status_code != 200:
                api_url = f"https://api.openreview.net/notes?id={paper_id}"
                response = self.session.get(api_url, timeout=10)
            
            response.raise_for_status()
            
            data = response.json()
            if not data.get('notes'):
                # Try direct note access
                api_url = f"https://api2.openreview.net/notes/id/{paper_id}"
                response = self.session.get(api_url, timeout=10)
                if response.status_code == 200:
                    note = response.json()
                    if note:
                        data = {'notes': [note]}
                    else:
                        return None
                else:
                    return None
            
            note = data['notes'][0]
            content = note.get('content', {})
            
            # Extract metadata - handle both old and new API formats
            # New API format
            if 'title' in content:
                if isinstance(content['title'], dict):
                    title = content['title'].get('value', 'Unknown Title')
                else:
                    title = content.get('title', 'Unknown Title')
            else:
                title = 'Unknown Title'
            
            # Extract authors
            authors = []
            if 'authors' in content:
                authors_data = content['authors']
                if isinstance(authors_data, dict):
                    authors = authors_data.get('value', [])
                elif isinstance(authors_data, list):
                    authors = authors_data
            
            # Extract abstract
            abstract = ''
            if 'abstract' in content:
                abstract_data = content['abstract']
                if isinstance(abstract_data, dict):
                    abstract = abstract_data.get('value', '')
                else:
                    abstract = abstract_data
            
            # Extract year from creation date or publication date
            year = 2024
            
            # Try tmdate (modification date) or cdate (creation date)
            if 'tmdate' in note:
                try:
                    year = int(str(note['tmdate'])[:4])
                except:
                    pass
            elif 'cdate' in note:
                cdate = note.get('cdate', 0)
                from datetime import datetime
                year = datetime.fromtimestamp(cdate / 1000).year if cdate else 2024
            
            # Try to get year from venue or other fields
            if 'venue' in content:
                venue = content.get('venue', '')
                if isinstance(venue, dict):
                    venue = venue.get('value', '')
                year_match = re.search(r'20\d{2}', str(venue))
                if year_match:
                    year = int(year_match.group(0))
            
            # URLs
            forum_url = f"https://openreview.net/forum?id={paper_id}"
            pdf_url = f"https://openreview.net/pdf?id={paper_id}"
            
            return FetchedPaper(
                title=title,
                authors=authors if authors else ['Unknown'],
                year=year,
                abstract=abstract,
                url=forum_url,
                pdf_url=pdf_url,
                source="OpenReview"
            )
            
        except Exception as e:
            print(f"Error fetching from OpenReview: {e}")
            # Try to extract basic info from the web page as fallback
            try:
                response = self.session.get(url, timeout=10)
                soup = BeautifulSoup(response.content, 'html.parser')
                
                # Try to get title from page
                title_elem = soup.find('h2', class_='citation_title')
                if not title_elem:
                    title_elem = soup.find('meta', property='og:title')
                    title = title_elem.get('content', 'Unknown Title') if title_elem else 'Unknown Title'
                else:
                    title = title_elem.text.strip()
                
                # Extract paper ID
                paper_id_match = re.search(r'[?&]id=([^&]+)', url)
                paper_id = paper_id_match.group(1) if paper_id_match else 'unknown'
                
                return FetchedPaper(
                    title=title,
                    authors=['Unknown'],
                    year=2024,
                    abstract='',
                    url=url,
                    pdf_url=f"https://openreview.net/pdf?id={paper_id}",
                    source="OpenReview"
                )
            except:
                return None
    
    def fetch_from_semantic_scholar(self, url: str) -> Optional[FetchedPaper]:
        """
        Fetch paper metadata from Semantic Scholar
        Supports URLs like:
        - https://www.semanticscholar.org/paper/XXXXX
        - Direct paper ID
        """
        try:
            # Extract paper ID
            paper_id_match = re.search(r'semanticscholar\.org/paper/([a-f0-9]+)', url)
            if paper_id_match:
                paper_id = paper_id_match.group(1)
            else:
                # Try using URL as paper ID directly
                paper_id = url.split('/')[-1]
            
            # Use Semantic Scholar API
            api_url = f"https://api.semanticscholar.org/graph/v1/paper/{paper_id}"
            params = {
                'fields': 'title,authors,year,abstract,externalIds,url,openAccessPdf'
            }
            
            response = self.session.get(api_url, params=params)
            response.raise_for_status()
            
            data = response.json()
            
            # Extract metadata
            title = data.get('title', 'Unknown Title')
            authors = [author['name'] for author in data.get('authors', [])]
            year = data.get('year', 2024)
            abstract = data.get('abstract', '')
            
            # Get DOI
            external_ids = data.get('externalIds', {})
            doi = external_ids.get('DOI')
            
            # Get URLs
            paper_url = data.get('url', f"https://www.semanticscholar.org/paper/{paper_id}")
            
            # Get PDF URL if available
            pdf_url = None
            open_access = data.get('openAccessPdf')
            if open_access:
                pdf_url = open_access.get('url')
            
            return FetchedPaper(
                title=title,
                authors=authors,
                year=year,
                abstract=abstract,
                doi=doi,
                url=paper_url,
                pdf_url=pdf_url,
                source="Semantic Scholar"
            )
            
        except Exception as e:
            print(f"Error fetching from Semantic Scholar: {e}")
            return None
    
    def fetch_from_doi(self, doi: str) -> Optional[FetchedPaper]:
        """
        Fetch paper metadata from DOI using CrossRef API
        """
        try:
            api_url = f"https://api.crossref.org/works/{doi}"
            response = self.session.get(api_url)
            response.raise_for_status()
            
            data = response.json()
            message = data.get('message', {})
            
            # Extract metadata
            title_list = message.get('title', [])
            title = title_list[0] if title_list else 'Unknown Title'
            
            # Extract authors
            authors = []
            for author in message.get('author', []):
                given = author.get('given', '')
                family = author.get('family', '')
                name = f"{given} {family}".strip()
                if name:
                    authors.append(name)
            
            # Extract year
            published = message.get('published-print') or message.get('published-online')
            year = 2024
            if published:
                date_parts = published.get('date-parts', [[]])[0]
                if date_parts:
                    year = date_parts[0]
            
            # Extract abstract
            abstract = message.get('abstract', '')
            
            # URL
            url = message.get('URL', f"https://doi.org/{doi}")
            
            return FetchedPaper(
                title=title,
                authors=authors,
                year=year,
                abstract=abstract,
                doi=doi,
                url=url,
                source="DOI/CrossRef"
            )
            
        except Exception as e:
            print(f"Error fetching from DOI: {e}")
            return None
    
    def fetch_from_webpage(self, url: str) -> Optional[FetchedPaper]:
        """
        Fetch paper metadata from generic webpage
        Uses HTML meta tags and heuristics
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Try to extract title
            title = None
            
            # Try meta tags
            meta_title = soup.find('meta', property='og:title')
            if meta_title:
                title = meta_title.get('content')
            
            if not title:
                meta_title = soup.find('meta', {'name': 'citation_title'})
                if meta_title:
                    title = meta_title.get('content')
            
            if not title:
                title_tag = soup.find('title')
                if title_tag:
                    title = title_tag.text.strip()
            
            # Try to extract authors
            authors = []
            
            # Try citation_author meta tags
            author_tags = soup.find_all('meta', {'name': 'citation_author'})
            for tag in author_tags:
                author = tag.get('content')
                if author:
                    authors.append(author)
            
            # Try to extract year
            year = 2024
            
            # Try citation_publication_date
            pub_date = soup.find('meta', {'name': 'citation_publication_date'})
            if pub_date:
                date_str = pub_date.get('content', '')
                year_match = re.search(r'(\d{4})', date_str)
                if year_match:
                    year = int(year_match.group(1))
            
            # Try to extract abstract
            abstract = None
            
            # Try meta description
            meta_desc = soup.find('meta', property='og:description')
            if meta_desc:
                abstract = meta_desc.get('content')
            
            if not abstract:
                meta_desc = soup.find('meta', {'name': 'description'})
                if meta_desc:
                    abstract = meta_desc.get('content')
            
            # Try to extract DOI
            doi = None
            doi_meta = soup.find('meta', {'name': 'citation_doi'})
            if doi_meta:
                doi = doi_meta.get('content')
            
            # Try to extract PDF URL
            pdf_url = None
            pdf_meta = soup.find('meta', {'name': 'citation_pdf_url'})
            if pdf_meta:
                pdf_url = pdf_meta.get('content')
            
            if title:
                return FetchedPaper(
                    title=title,
                    authors=authors if authors else ['Unknown'],
                    year=year,
                    abstract=abstract,
                    doi=doi,
                    url=url,
                    pdf_url=pdf_url,
                    source="Web Page"
                )
            
            return None
            
        except Exception as e:
            print(f"Error fetching from webpage: {e}")
            return None
    
    def download_pdf(self, pdf_url: str, output_path: str) -> bool:
        """
        Download PDF from URL
        """
        try:
            response = self.session.get(pdf_url, stream=True, timeout=30)
            response.raise_for_status()
            
            with open(output_path, 'wb') as f:
                for chunk in response.iter_content(chunk_size=8192):
                    f.write(chunk)
            
            return True
            
        except Exception as e:
            print(f"Error downloading PDF: {e}")
            return False


def test_fetcher():
    """Test the paper fetcher with various sources"""
    
    fetcher = PaperFetcher()
    
    test_urls = [
        ("arXiv", "https://arxiv.org/abs/1706.03762"),
        ("arXiv PDF", "https://arxiv.org/pdf/1706.03762.pdf"),
        ("Semantic Scholar", "https://www.semanticscholar.org/paper/Attention-is-All-you-Need-Vaswani-Shazeer/204e3073870fae3d05bcbc2f6a8e263d9b72e776"),
    ]
    
    print("Testing Paper Fetcher")
    print("=" * 80)
    
    for source, url in test_urls:
        print(f"\n{source}: {url}")
        paper = fetcher.fetch_from_url(url)
        
        if paper:
            print(f"  ✓ Title: {paper.title[:60]}")
            print(f"  ✓ Authors: {', '.join(paper.authors[:3])}")
            print(f"  ✓ Year: {paper.year}")
            print(f"  ✓ Source: {paper.source}")
            if paper.abstract:
                print(f"  ✓ Abstract: {paper.abstract[:100]}...")
            if paper.pdf_url:
                print(f"  ✓ PDF URL: {paper.pdf_url}")
        else:
            print("  ✗ Failed to fetch")
    
    print("\n" + "=" * 80)


if __name__ == "__main__":
    test_fetcher()
