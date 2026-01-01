"""
Paper storage backend with compression support
"""
import json
import os
import shutil
import zipfile
from dataclasses import dataclass, asdict, field
from datetime import datetime
from pathlib import Path
from typing import List, Optional, Dict
import hashlib


@dataclass
class Paper:
    """Paper metadata model"""
    id: str
    title: str
    authors: List[str]
    year: int
    doi: Optional[str] = None
    url: Optional[str] = None
    bibtex: Optional[str] = None
    abstract: Optional[str] = None
    flags: List[str] = field(default_factory=list)
    categories: List[str] = field(default_factory=list)
    notes: str = ""
    pdf_filename: Optional[str] = None
    added_date: str = field(default_factory=lambda: datetime.now().isoformat())
    
    def generate_bibtex(self) -> str:
        """Generate bibtex entry from metadata"""
        if self.bibtex:
            return self.bibtex
        
        # Generate citation key
        first_author = self.authors[0].split()[-1] if self.authors else "Unknown"
        cite_key = f"{first_author}{self.year}"
        
        # Build bibtex
        bibtex_lines = [f"@article{{{cite_key},"]
        bibtex_lines.append(f"  title = {{{self.title}}},")
        
        if self.authors:
            authors_str = " and ".join(self.authors)
            bibtex_lines.append(f"  author = {{{authors_str}}},")
        
        bibtex_lines.append(f"  year = {{{self.year}}},")
        
        if self.doi:
            bibtex_lines.append(f"  doi = {{{self.doi}}},")
        
        if self.url:
            bibtex_lines.append(f"  url = {{{self.url}}},")
        
        bibtex_lines.append("}")
        
        return "\n".join(bibtex_lines)


class PaperStorage:
    """Manage paper storage with compression"""
    
    def __init__(self, storage_dir: str = "paper_library"):
        self.storage_dir = Path(storage_dir)
        self.storage_dir.mkdir(exist_ok=True)
        
        self.metadata_file = self.storage_dir / "metadata.json"
        self.pdfs_dir = self.storage_dir / "pdfs"
        self.pdfs_dir.mkdir(exist_ok=True)
        
        self.papers: Dict[str, Paper] = {}
        self.load_metadata()
    
    def generate_paper_id(self, title: str, authors: List[str]) -> str:
        """Generate unique paper ID from title and authors"""
        data = f"{title}{''.join(authors)}".encode()
        return hashlib.md5(data).hexdigest()[:12]
    
    def load_metadata(self):
        """Load metadata from JSON file"""
        if self.metadata_file.exists():
            with open(self.metadata_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.papers = {
                    pid: Paper(**paper_data) 
                    for pid, paper_data in data.items()
                }
    
    def save_metadata(self):
        """Save metadata to JSON file"""
        data = {
            pid: asdict(paper) 
            for pid, paper in self.papers.items()
        }
        with open(self.metadata_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=2, ensure_ascii=False)
    
    def add_paper(self, paper: Paper, pdf_path: Optional[str] = None) -> str:
        """Add a new paper to the library"""
        if not paper.id:
            paper.id = self.generate_paper_id(paper.title, paper.authors)
        
        # Handle PDF if provided
        if pdf_path and os.path.exists(pdf_path):
            pdf_filename = f"{paper.id}.pdf.zip"
            compressed_path = self.pdfs_dir / pdf_filename
            
            # Compress PDF
            with zipfile.ZipFile(compressed_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                zipf.write(pdf_path, arcname=f"{paper.id}.pdf")
            
            paper.pdf_filename = pdf_filename
        
        self.papers[paper.id] = paper
        self.save_metadata()
        return paper.id
    
    def update_paper(self, paper_id: str, **kwargs):
        """Update paper metadata"""
        if paper_id not in self.papers:
            raise ValueError(f"Paper {paper_id} not found")
        
        paper = self.papers[paper_id]
        for key, value in kwargs.items():
            if hasattr(paper, key):
                setattr(paper, key, value)
        
        self.save_metadata()
    
    def delete_paper(self, paper_id: str):
        """Delete a paper from the library"""
        if paper_id not in self.papers:
            raise ValueError(f"Paper {paper_id} not found")
        
        paper = self.papers[paper_id]
        
        # Delete PDF if exists
        if paper.pdf_filename:
            pdf_path = self.pdfs_dir / paper.pdf_filename
            if pdf_path.exists():
                pdf_path.unlink()
        
        del self.papers[paper_id]
        self.save_metadata()
    
    def get_paper(self, paper_id: str) -> Optional[Paper]:
        """Get paper by ID"""
        return self.papers.get(paper_id)
    
    def get_all_papers(self) -> List[Paper]:
        """Get all papers"""
        return list(self.papers.values())
    
    def search_papers(self, query: str = "", category: Optional[str] = None, 
                     flag: Optional[str] = None) -> List[Paper]:
        """Search papers by query, category, or flag"""
        results = self.papers.values()
        
        if query:
            query_lower = query.lower()
            results = [
                p for p in results 
                if query_lower in p.title.lower() 
                or any(query_lower in author.lower() for author in p.authors)
            ]
        
        if category:
            results = [p for p in results if category in p.categories]
        
        if flag:
            results = [p for p in results if flag in p.flags]
        
        return list(results)
    
    def export_pdf(self, paper_id: str, output_path: str) -> bool:
        """Export PDF from compressed storage"""
        paper = self.papers.get(paper_id)
        if not paper or not paper.pdf_filename:
            return False
        
        compressed_path = self.pdfs_dir / paper.pdf_filename
        if not compressed_path.exists():
            return False
        
        # Extract PDF
        with zipfile.ZipFile(compressed_path, 'r') as zipf:
            # Get the first (and only) file
            pdf_name = zipf.namelist()[0]
            with zipf.open(pdf_name) as source, open(output_path, 'wb') as target:
                shutil.copyfileobj(source, target)
        
        return True
    
    def get_pdf_path(self, paper_id: str) -> Optional[Path]:
        """Get temporary PDF path for viewing"""
        paper = self.papers.get(paper_id)
        if not paper or not paper.pdf_filename:
            return None
        
        compressed_path = self.pdfs_dir / paper.pdf_filename
        if not compressed_path.exists():
            return None
        
        # Extract to temp location
        temp_dir = self.storage_dir / "temp"
        temp_dir.mkdir(exist_ok=True)
        temp_pdf = temp_dir / f"{paper.id}.pdf"
        
        with zipfile.ZipFile(compressed_path, 'r') as zipf:
            pdf_name = zipf.namelist()[0]
            with zipf.open(pdf_name) as source, open(temp_pdf, 'wb') as target:
                shutil.copyfileobj(source, target)
        
        return temp_pdf
    
    def get_all_categories(self) -> List[str]:
        """Get all unique categories"""
        categories = set()
        for paper in self.papers.values():
            categories.update(paper.categories)
        return sorted(list(categories))
    
    def get_all_flags(self) -> List[str]:
        """Get all unique flags"""
        flags = set()
        for paper in self.papers.values():
            flags.update(paper.flags)
        return sorted(list(flags))
