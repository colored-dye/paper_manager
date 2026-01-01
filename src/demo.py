#!/usr/bin/env python3
"""
Demo script to showcase the Academic Paper Manager features
This script demonstrates all functionality without requiring the TUI
"""

from paper_storage import Paper, PaperStorage
import json
from dataclasses import asdict


def demo():
    """Comprehensive demonstration of all features"""
    
    print("=" * 80)
    print("Academic Paper Manager - Feature Demo")
    print("=" * 80)
    
    # Initialize storage
    print("\n1. Initializing storage...")
    storage = PaperStorage("demo_library")
    print("   ✓ Storage initialized at: demo_library/")
    
    # Add papers
    print("\n2. Adding papers...")
    
    papers_data = [
        {
            "title": "Attention Is All You Need",
            "authors": ["Vaswani, Ashish", "Shazeer, Noam", "Parmar, Niki"],
            "year": 2017,
            "doi": "10.48550/arXiv.1706.03762",
            "url": "https://arxiv.org/abs/1706.03762",
            "categories": ["Deep Learning", "NLP", "Transformers"],
            "flags": ["important", "foundational"],
            "abstract": "The dominant sequence transduction models..."
        },
        {
            "title": "BERT: Pre-training of Deep Bidirectional Transformers",
            "authors": ["Devlin, Jacob", "Chang, Ming-Wei", "Lee, Kenton"],
            "year": 2019,
            "doi": "10.18653/v1/N19-1423",
            "categories": ["Deep Learning", "NLP"],
            "flags": ["important", "to-read"],
        },
        {
            "title": "ResNet: Deep Residual Learning",
            "authors": ["He, Kaiming", "Zhang, Xiangyu", "Ren, Shaoqing"],
            "year": 2016,
            "categories": ["Deep Learning", "Computer Vision"],
            "flags": ["foundational"],
        }
    ]
    
    paper_ids = []
    for paper_data in papers_data:
        paper = Paper(id="", **paper_data)
        paper_id = storage.add_paper(paper)
        paper_ids.append(paper_id)
        print(f"   ✓ Added: {paper.title[:50]}")
    
    # Display all papers
    print("\n3. Displaying all papers...")
    all_papers = storage.get_all_papers()
    for i, paper in enumerate(all_papers, 1):
        print(f"\n   Paper {i}:")
        print(f"   Title: {paper.title}")
        print(f"   Authors: {', '.join(paper.authors)}")
        print(f"   Year: {paper.year}")
        print(f"   Categories: {', '.join(paper.categories)}")
        print(f"   Flags: {', '.join(paper.flags)}")
        print(f"   ID: {paper.id}")
    
    # Search functionality
    print("\n4. Testing search functionality...")
    
    print("\n   a) Search by keyword 'BERT':")
    results = storage.search_papers(query="BERT")
    for paper in results:
        print(f"      - {paper.title}")
    
    print("\n   b) Search by category 'Deep Learning':")
    results = storage.search_papers(category="Deep Learning")
    for paper in results:
        print(f"      - {paper.title}")
    
    print("\n   c) Search by flag 'foundational':")
    results = storage.search_papers(flag="foundational")
    for paper in results:
        print(f"      - {paper.title}")
    
    # Update paper
    print("\n5. Updating paper metadata...")
    paper_to_update = paper_ids[0]
    storage.update_paper(
        paper_to_update,
        notes="This is a groundbreaking paper on transformers!",
        flags=["important", "foundational", "cited"]
    )
    updated = storage.get_paper(paper_to_update)
    print(f"   ✓ Updated paper: {updated.title}")
    print(f"   New flags: {', '.join(updated.flags)}")
    print(f"   Notes: {updated.notes}")
    
    # BibTeX generation
    print("\n6. Generating BibTeX citations...")
    for paper in all_papers[:2]:
        bibtex = paper.generate_bibtex()
        print(f"\n   {paper.title[:50]}:")
        print("   " + "\n   ".join(bibtex.split("\n")))
    
    # Statistics
    print("\n7. Library statistics...")
    categories = storage.get_all_categories()
    flags = storage.get_all_flags()
    print(f"   Total papers: {len(all_papers)}")
    print(f"   Categories: {', '.join(categories)}")
    print(f"   Flags: {', '.join(flags)}")
    
    # Export to JSON
    print("\n8. Exporting to JSON...")
    export_data = [asdict(p) for p in all_papers]
    with open("demo_export.json", "w", encoding="utf-8") as f:
        json.dump(export_data, f, indent=2, ensure_ascii=False)
    print("   ✓ Exported to: demo_export.json")
    
    # Delete a paper
    print("\n9. Deleting a paper...")
    paper_to_delete = paper_ids[-1]
    deleted_paper = storage.get_paper(paper_to_delete)
    storage.delete_paper(paper_to_delete)
    print(f"   ✓ Deleted: {deleted_paper.title}")
    print(f"   Remaining papers: {len(storage.get_all_papers())}")
    
    # Save metadata
    print("\n10. Saving all changes...")
    storage.save_metadata()
    print("   ✓ Metadata saved to: demo_library/metadata.json")
    
    print("\n" + "=" * 80)
    print("Demo complete! Check the 'demo_library' folder for saved data.")
    print("=" * 80)
    
    print("\n📝 Next steps:")
    print("   1. Run 'python main.py' to start the TUI application")
    print("   2. The demo library will be available in the app")
    print("   3. Try the keyboard shortcuts: a, e, d, v, n, b, x, q")
    print("\n🧹 Cleanup:")
    print("   To remove demo data: rm -rf demo_library demo_export.json")


def quick_test():
    """Quick functionality test"""
    print("\n🧪 Running quick functionality tests...\n")
    
    storage = PaperStorage("test_library")
    
    # Test 1: Add paper
    paper = Paper(
        id="",
        title="Test Paper",
        authors=["Test Author"],
        year=2024,
        categories=["Test"],
        flags=["test"]
    )
    paper_id = storage.add_paper(paper)
    assert storage.get_paper(paper_id) is not None
    print("✓ Test 1: Add paper - PASSED")
    
    # Test 2: Update paper
    storage.update_paper(paper_id, notes="Test notes")
    updated = storage.get_paper(paper_id)
    assert updated.notes == "Test notes"
    print("✓ Test 2: Update paper - PASSED")
    
    # Test 3: Search
    results = storage.search_papers(query="Test")
    assert len(results) == 1
    print("✓ Test 3: Search - PASSED")
    
    # Test 4: BibTeX generation
    bibtex = updated.generate_bibtex()
    assert "Test Paper" in bibtex
    print("✓ Test 4: BibTeX generation - PASSED")
    
    # Test 5: Delete paper
    storage.delete_paper(paper_id)
    assert storage.get_paper(paper_id) is None
    print("✓ Test 5: Delete paper - PASSED")
    
    # Cleanup
    import shutil
    shutil.rmtree("test_library")
    
    print("\n✅ All tests passed!\n")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        quick_test()
    else:
        demo()
