#!/usr/bin/env python3
"""
Test script for URL import functionality
Tests various paper sources: arXiv, OpenReview, Semantic Scholar, and general web pages
"""

from paper_importer import PaperImporter


def test_arxiv():
    """Test arXiv import"""
    print("\n" + "="*80)
    print("Testing arXiv Import")
    print("="*80)
    
    importer = PaperImporter()
    
    test_cases = [
        ("https://arxiv.org/abs/1706.03762", "Attention Is All You Need"),
        ("https://arxiv.org/pdf/1810.04805.pdf", "BERT"),
        ("2103.14030", "arXiv ID only"),
        ("arxiv:1512.03385", "arXiv prefix notation"),
    ]
    
    for url, description in test_cases:
        print(f"\n📄 Testing: {description}")
        print(f"   URL: {url}")
        
        paper = importer.import_from_url(url)
        
        if paper:
            print(f"   ✓ Title: {paper.title[:70]}")
            print(f"   ✓ Authors: {', '.join(paper.authors[:3])}")
            if len(paper.authors) > 3:
                print(f"              ... and {len(paper.authors) - 3} more")
            print(f"   ✓ Year: {paper.year}")
            print(f"   ✓ Source: {paper.source}")
            if paper.abstract:
                print(f"   ✓ Abstract: {paper.abstract[:100]}...")
            if paper.pdf_url:
                print(f"   ✓ PDF: {paper.pdf_url}")
        else:
            print(f"   ✗ Import failed")


def test_semantic_scholar():
    """Test Semantic Scholar import"""
    print("\n" + "="*80)
    print("Testing Semantic Scholar Import")
    print("="*80)
    
    importer = PaperImporter()
    
    # Note: Semantic Scholar paper IDs
    test_cases = [
        "https://www.semanticscholar.org/paper/Attention-is-All-you-Need-Vaswani-Shazeer/204e3073870fae3d05bcbc2f6a8e263d9b72e776",
    ]
    
    for url in test_cases:
        print(f"\n📄 Testing Semantic Scholar")
        print(f"   URL: {url[:80]}...")
        
        paper = importer.import_from_url(url)
        
        if paper:
            print(f"   ✓ Title: {paper.title[:70]}")
            print(f"   ✓ Authors: {', '.join(paper.authors[:3])}")
            print(f"   ✓ Year: {paper.year}")
            print(f"   ✓ Source: {paper.source}")
            if paper.doi:
                print(f"   ✓ DOI: {paper.doi}")
        else:
            print(f"   ✗ Import failed")


def test_webpage():
    """Test general webpage import"""
    print("\n" + "="*80)
    print("Testing General Webpage Import (Meta Tags)")
    print("="*80)
    
    importer = PaperImporter()
    
    # Common academic sites with meta tags
    test_cases = [
        "https://arxiv.org/abs/1706.03762",  # arXiv as webpage
    ]
    
    for url in test_cases:
        print(f"\n📄 Testing webpage")
        print(f"   URL: {url}")
        
        paper = importer.import_from_webpage(url)
        
        if paper:
            print(f"   ✓ Title: {paper.title[:70]}")
            print(f"   ✓ Authors: {', '.join(paper.authors[:3])}")
            print(f"   ✓ Year: {paper.year}")
            print(f"   ✓ Source: {paper.source}")
        else:
            print(f"   ✗ Import failed")


def test_auto_detect():
    """Test automatic source detection"""
    print("\n" + "="*80)
    print("Testing Auto-Detection")
    print("="*80)
    
    importer = PaperImporter()
    
    test_cases = [
        ("https://arxiv.org/abs/1706.03762", "arXiv"),
        ("2103.14030", "arXiv"),
    ]
    
    for url, expected_source in test_cases:
        print(f"\n📄 Testing: {url}")
        print(f"   Expected: {expected_source}")
        
        paper = importer.import_from_url(url)
        
        if paper:
            print(f"   ✓ Detected: {paper.source}")
            print(f"   ✓ Title: {paper.title[:70]}")
            
            if paper.source.lower() == expected_source.lower():
                print(f"   ✓ Source detection correct!")
            else:
                print(f"   ⚠ Source mismatch")
        else:
            print(f"   ✗ Import failed")


def interactive_test():
    """Interactive testing mode"""
    print("\n" + "="*80)
    print("Interactive Import Test")
    print("="*80)
    print("\nEnter URLs to test (or 'quit' to exit)")
    print("Examples:")
    print("  - https://arxiv.org/abs/1706.03762")
    print("  - 2103.14030")
    print("  - https://semanticscholar.org/paper/...")
    print("  - https://openreview.net/forum?id=...")
    
    importer = PaperImporter()
    
    while True:
        print("\n" + "-"*80)
        url = input("Enter URL: ").strip()
        
        if url.lower() in ['quit', 'exit', 'q']:
            break
        
        if not url:
            continue
        
        print(f"\nImporting from: {url}")
        paper = importer.import_from_url(url)
        
        if paper:
            print(f"\n✓ Successfully imported from {paper.source}!")
            print(f"\nTitle: {paper.title}")
            print(f"Authors: {', '.join(paper.authors)}")
            print(f"Year: {paper.year}")
            
            if paper.abstract:
                print(f"\nAbstract:\n{paper.abstract[:300]}...")
            
            if paper.doi:
                print(f"\nDOI: {paper.doi}")
            
            if paper.pdf_url:
                print(f"\nPDF available at: {paper.pdf_url}")
                
                download = input("\nDownload PDF? (y/n): ").strip().lower()
                if download == 'y':
                    output = f"test_paper_{paper.year}.pdf"
                    print(f"Downloading to {output}...")
                    if importer.download_pdf(paper.pdf_url, output):
                        print(f"✓ PDF saved to {output}")
                    else:
                        print("✗ PDF download failed")
        else:
            print("\n✗ Import failed. Please check the URL and try again.")


def main():
    """Run all tests"""
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "interactive":
        interactive_test()
    else:
        print("\n" + "="*80)
        print("Paper Importer Test Suite")
        print("="*80)
        
        test_arxiv()
        test_auto_detect()
        
        # Optional: uncomment to test other sources
        # test_semantic_scholar()  # Requires valid paper ID
        # test_webpage()
        
        print("\n" + "="*80)
        print("Tests Complete!")
        print("="*80)
        print("\nRun with 'interactive' argument for interactive testing:")
        print("  python test_import.py interactive")


if __name__ == "__main__":
    main()
