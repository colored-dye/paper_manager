#!/usr/bin/env python3
"""
Example script for batch importing papers into the paper manager
"""

from paper_storage import Paper, PaperStorage


def batch_import_example():
    """Example of batch importing papers"""
    
    storage = PaperStorage()
    
    # Example papers to import
    papers_to_import = [
        {
            "title": "Attention Is All You Need",
            "authors": ["Vaswani, Ashish", "Shazeer, Noam", "Parmar, Niki", 
                       "Uszkoreit, Jakob", "Jones, Llion", "Gomez, Aidan N.", 
                       "Kaiser, Lukasz", "Polosukhin, Illia"],
            "year": 2017,
            "doi": "10.48550/arXiv.1706.03762",
            "url": "https://arxiv.org/abs/1706.03762",
            "categories": ["Deep Learning", "NLP", "Transformers"],
            "flags": ["important", "foundational"],
            "abstract": "The dominant sequence transduction models are based on complex recurrent or convolutional neural networks...",
            "pdf_path": None  # Set to actual path if you have the PDF
        },
        {
            "title": "BERT: Pre-training of Deep Bidirectional Transformers for Language Understanding",
            "authors": ["Devlin, Jacob", "Chang, Ming-Wei", "Lee, Kenton", "Toutanova, Kristina"],
            "year": 2019,
            "doi": "10.18653/v1/N19-1423",
            "url": "https://arxiv.org/abs/1810.04805",
            "categories": ["Deep Learning", "NLP", "Pre-training"],
            "flags": ["important", "to-read"],
            "abstract": "We introduce a new language representation model called BERT...",
            "pdf_path": None
        },
        {
            "title": "Deep Residual Learning for Image Recognition",
            "authors": ["He, Kaiming", "Zhang, Xiangyu", "Ren, Shaoqing", "Sun, Jian"],
            "year": 2016,
            "doi": "10.1109/CVPR.2016.90",
            "url": "https://arxiv.org/abs/1512.03385",
            "categories": ["Deep Learning", "Computer Vision", "CNN"],
            "flags": ["important", "foundational"],
            "abstract": "Deeper neural networks are more difficult to train...",
            "pdf_path": None
        },
        {
            "title": "Generative Adversarial Networks",
            "authors": ["Goodfellow, Ian", "Pouget-Abadie, Jean", "Mirza, Mehdi"],
            "year": 2014,
            "doi": "10.48550/arXiv.1406.2661",
            "url": "https://arxiv.org/abs/1406.2661",
            "categories": ["Deep Learning", "Generative Models", "GAN"],
            "flags": ["important", "foundational"],
            "abstract": "We propose a new framework for estimating generative models...",
            "pdf_path": None
        },
    ]
    
    print("Starting batch import...")
    print(f"Importing {len(papers_to_import)} papers...\n")
    
    for paper_data in papers_to_import:
        # Extract PDF path if provided
        pdf_path = paper_data.pop("pdf_path", None)
        
        # Create Paper object
        paper = Paper(
            id="",  # Will be auto-generated
            **paper_data
        )
        
        # Add to storage
        paper_id = storage.add_paper(paper, pdf_path)
        
        print(f"✓ Added: {paper.title[:60]}")
        print(f"  ID: {paper_id}")
        print(f"  Authors: {', '.join(paper.authors[:2])}...")
        print(f"  Categories: {', '.join(paper.categories)}")
        print()
    
    print(f"\nBatch import complete!")
    print(f"Total papers in library: {len(storage.papers)}")


def export_to_json():
    """Export all papers to JSON file"""
    import json
    from dataclasses import asdict
    
    storage = PaperStorage()
    papers = storage.get_all_papers()
    
    output = []
    for paper in papers:
        paper_dict = asdict(paper)
        output.append(paper_dict)
    
    with open("papers_export.json", "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    
    print(f"Exported {len(papers)} papers to papers_export.json")


def import_from_json(json_file: str):
    """Import papers from JSON file"""
    import json
    
    storage = PaperStorage()
    
    with open(json_file, "r", encoding="utf-8") as f:
        papers_data = json.load(f)
    
    print(f"Importing {len(papers_data)} papers from {json_file}...\n")
    
    for paper_data in papers_data:
        paper = Paper(**paper_data)
        storage.add_paper(paper)
        print(f"✓ Imported: {paper.title[:60]}")
    
    print(f"\nImport complete! Total papers: {len(storage.papers)}")


def search_example():
    """Example of searching papers"""
    storage = PaperStorage()
    
    # Search by keyword
    print("Papers about 'transformer':")
    results = storage.search_papers(query="transformer")
    for paper in results:
        print(f"  - {paper.title}")
    
    print("\nPapers in 'Deep Learning' category:")
    results = storage.search_papers(category="Deep Learning")
    for paper in results:
        print(f"  - {paper.title}")
    
    print("\nPapers flagged as 'important':")
    results = storage.search_papers(flag="important")
    for paper in results:
        print(f"  - {paper.title}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        command = sys.argv[1]
        
        if command == "import":
            batch_import_example()
        elif command == "export":
            export_to_json()
        elif command == "import-json" and len(sys.argv) > 2:
            import_from_json(sys.argv[2])
        elif command == "search":
            search_example()
        else:
            print("Unknown command. Available commands:")
            print("  python batch_import.py import          - Import example papers")
            print("  python batch_import.py export          - Export papers to JSON")
            print("  python batch_import.py import-json <file> - Import from JSON")
            print("  python batch_import.py search          - Search examples")
    else:
        print("Paper Manager - Batch Import Tool")
        print("\nUsage:")
        print("  python batch_import.py import          - Import example papers")
        print("  python batch_import.py export          - Export papers to JSON")
        print("  python batch_import.py import-json <file> - Import from JSON")
        print("  python batch_import.py search          - Search examples")
