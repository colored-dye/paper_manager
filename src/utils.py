#!/usr/bin/env python3
"""
Advanced utilities for the Academic Paper Manager
"""

from paper_storage import Paper, PaperStorage
from dataclasses import asdict
import json
import sys
from typing import List


class PaperManagerUtils:
    """Utility functions for paper management"""
    
    def __init__(self, storage_dir: str = "paper_library"):
        self.storage = PaperStorage(storage_dir)
    
    def generate_reading_list(self, flag: str = "to-read") -> List[Paper]:
        """Generate a reading list based on flag"""
        papers = self.storage.search_papers(flag=flag)
        papers.sort(key=lambda p: p.year, reverse=True)
        return papers
    
    def print_reading_list(self, flag: str = "to-read"):
        """Print a formatted reading list"""
        papers = self.generate_reading_list(flag)
        
        print(f"\n📚 Reading List ({flag})")
        print("=" * 80)
        
        if not papers:
            print("No papers found with this flag.")
            return
        
        for i, paper in enumerate(papers, 1):
            print(f"\n{i}. {paper.title}")
            print(f"   Authors: {', '.join(paper.authors[:3])}")
            if len(paper.authors) > 3:
                print(f"            et al.")
            print(f"   Year: {paper.year}")
            print(f"   Categories: {', '.join(paper.categories)}")
            if paper.doi:
                print(f"   DOI: {paper.doi}")
    
    def export_bibtex_file(self, output_file: str = "references.bib"):
        """Export all papers as BibTeX file"""
        papers = self.storage.get_all_papers()
        
        with open(output_file, 'w', encoding='utf-8') as f:
            for paper in papers:
                bibtex = paper.generate_bibtex()
                f.write(bibtex)
                f.write("\n\n")
        
        print(f"✓ Exported {len(papers)} citations to {output_file}")
    
    def statistics(self):
        """Print library statistics"""
        papers = self.storage.get_all_papers()
        
        # Basic stats
        total = len(papers)
        with_pdf = sum(1 for p in papers if p.pdf_filename)
        with_notes = sum(1 for p in papers if p.notes)
        
        # Year distribution
        years = {}
        for paper in papers:
            years[paper.year] = years.get(paper.year, 0) + 1
        
        # Category distribution
        categories = {}
        for paper in papers:
            for cat in paper.categories:
                categories[cat] = categories.get(cat, 0) + 1
        
        # Flag distribution
        flags = {}
        for paper in papers:
            for flag in paper.flags:
                flags[flag] = flags.get(flag, 0) + 1
        
        # Print statistics
        print("\n📊 Library Statistics")
        print("=" * 80)
        print(f"\nTotal Papers: {total}")
        print(f"Papers with PDFs: {with_pdf} ({with_pdf/total*100:.1f}%)" if total > 0 else "")
        print(f"Papers with Notes: {with_notes} ({with_notes/total*100:.1f}%)" if total > 0 else "")
        
        print(f"\n📅 Papers by Year:")
        for year in sorted(years.keys(), reverse=True)[:10]:
            print(f"  {year}: {years[year]} papers")
        
        print(f"\n📁 Top Categories:")
        sorted_cats = sorted(categories.items(), key=lambda x: x[1], reverse=True)
        for cat, count in sorted_cats[:10]:
            print(f"  {cat}: {count} papers")
        
        print(f"\n🏷️  Top Flags:")
        sorted_flags = sorted(flags.items(), key=lambda x: x[1], reverse=True)
        for flag, count in sorted_flags[:10]:
            print(f"  {flag}: {count} papers")
    
    def find_duplicates(self):
        """Find potential duplicate papers"""
        papers = self.storage.get_all_papers()
        
        # Group by normalized title
        title_groups = {}
        for paper in papers:
            normalized = paper.title.lower().strip()
            if normalized not in title_groups:
                title_groups[normalized] = []
            title_groups[normalized].append(paper)
        
        duplicates = {title: papers for title, papers in title_groups.items() if len(papers) > 1}
        
        if duplicates:
            print("\n⚠️  Potential Duplicates Found:")
            print("=" * 80)
            for title, papers in duplicates.items():
                print(f"\n'{title}'")
                for paper in papers:
                    print(f"  - ID: {paper.id}, Year: {paper.year}, Authors: {', '.join(paper.authors[:2])}")
        else:
            print("\n✓ No duplicates found!")
    
    def cleanup_temp(self):
        """Clean up temporary files"""
        import shutil
        from pathlib import Path
        
        temp_dir = Path(self.storage.storage_dir) / "temp"
        if temp_dir.exists():
            shutil.rmtree(temp_dir)
            temp_dir.mkdir()
            print("✓ Cleaned up temporary files")
        else:
            print("✓ No temporary files to clean")
    
    def export_markdown_list(self, output_file: str = "papers.md"):
        """Export papers as a markdown list"""
        papers = self.storage.get_all_papers()
        papers.sort(key=lambda p: (p.year, p.title), reverse=True)
        
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write("# Academic Papers Library\n\n")
            
            # Group by year
            current_year = None
            for paper in papers:
                if paper.year != current_year:
                    current_year = paper.year
                    f.write(f"\n## {current_year}\n\n")
                
                f.write(f"### {paper.title}\n\n")
                f.write(f"**Authors:** {', '.join(paper.authors)}\n\n")
                
                if paper.categories:
                    f.write(f"**Categories:** {', '.join(paper.categories)}\n\n")
                
                if paper.flags:
                    f.write(f"**Flags:** {', '.join(paper.flags)}\n\n")
                
                if paper.doi:
                    f.write(f"**DOI:** [{paper.doi}](https://doi.org/{paper.doi})\n\n")
                elif paper.url:
                    f.write(f"**URL:** {paper.url}\n\n")
                
                if paper.abstract:
                    f.write(f"**Abstract:** {paper.abstract[:200]}...\n\n")
                
                if paper.notes:
                    f.write(f"**Notes:** {paper.notes[:200]}...\n\n")
                
                f.write("---\n\n")
        
        print(f"✓ Exported {len(papers)} papers to {output_file}")
    
    def backup(self, backup_name: str = None):
        """Create a backup of the library"""
        import shutil
        from datetime import datetime
        
        if not backup_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_name = f"paper_library_backup_{timestamp}"
        
        shutil.copytree(self.storage.storage_dir, backup_name)
        print(f"✓ Backup created: {backup_name}")


def main():
    """Main CLI interface"""
    if len(sys.argv) < 2:
        print("Academic Paper Manager - Advanced Utilities")
        print("\nUsage: python utils.py <command> [options]")
        print("\nCommands:")
        print("  stats              - Show library statistics")
        print("  reading-list       - Show reading list (to-read flag)")
        print("  export-bibtex      - Export all citations to references.bib")
        print("  export-markdown    - Export papers to papers.md")
        print("  duplicates         - Find potential duplicate papers")
        print("  cleanup            - Clean up temporary files")
        print("  backup [name]      - Create backup of library")
        return
    
    command = sys.argv[1]
    utils = PaperManagerUtils()
    
    if command == "stats":
        utils.statistics()
    
    elif command == "reading-list":
        flag = sys.argv[2] if len(sys.argv) > 2 else "to-read"
        utils.print_reading_list(flag)
    
    elif command == "export-bibtex":
        output = sys.argv[2] if len(sys.argv) > 2 else "references.bib"
        utils.export_bibtex_file(output)
    
    elif command == "export-markdown":
        output = sys.argv[2] if len(sys.argv) > 2 else "papers.md"
        utils.export_markdown_list(output)
    
    elif command == "duplicates":
        utils.find_duplicates()
    
    elif command == "cleanup":
        utils.cleanup_temp()
    
    elif command == "backup":
        backup_name = sys.argv[2] if len(sys.argv) > 2 else None
        utils.backup(backup_name)
    
    else:
        print(f"Unknown command: {command}")
        print("Run 'python utils.py' for help")


if __name__ == "__main__":
    main()
