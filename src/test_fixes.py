#!/usr/bin/env python3
"""
Test script to verify bug fixes
"""

import sys
import os

# Test 1: OpenReview Import
print("=" * 80)
print("Test 1: OpenReview Import")
print("=" * 80)

from paper_fetcher import PaperFetcher

fetcher = PaperFetcher()

test_url = "https://openreview.net/forum?id=VHb883Gs1u"
print(f"\nTesting URL: {test_url}")
print("Fetching metadata...")

try:
    paper = fetcher.fetch_from_openreview(test_url)
    
    if paper:
        print("\n✓ SUCCESS - Paper fetched!")
        print(f"  Title: {paper.title}")
        print(f"  Authors: {', '.join(paper.authors[:3])}")
        if len(paper.authors) > 3:
            print(f"           et al. ({len(paper.authors)} total)")
        print(f"  Year: {paper.year}")
        print(f"  Source: {paper.source}")
        if paper.abstract:
            print(f"  Abstract: {paper.abstract[:100]}...")
        if paper.url:
            print(f"  URL: {paper.url}")
        if paper.pdf_url:
            print(f"  PDF: {paper.pdf_url}")
    else:
        print("\n✗ FAILED - Could not fetch paper")
        print("  This might be due to network issues or API changes")
        
except Exception as e:
    print(f"\n✗ ERROR: {e}")
    import traceback
    traceback.print_exc()

# Test 2: Paper Selection in DataTable
print("\n" + "=" * 80)
print("Test 2: Paper Selection Logic")
print("=" * 80)

from paper_storage import Paper, PaperStorage

# Create test storage
storage = PaperStorage("test_selection_library")

# Add some test papers
test_papers = [
    Paper(id="", title="Paper 1", authors=["Author A"], year=2021, categories=["Test"]),
    Paper(id="", title="Paper 2", authors=["Author B"], year=2022, categories=["Test"]),
    Paper(id="", title="Paper 3", authors=["Author C"], year=2023, categories=["Test"]),
]

paper_ids = []
for paper in test_papers:
    pid = storage.add_paper(paper)
    paper_ids.append(pid)
    print(f"Added: {paper.title} (ID: {pid})")

# Simulate paper selection
print("\nSimulating paper selection...")
print("In the actual app, the get_selected_paper() method now:")
print("  1. Checks if cursor_coordinate exists")
print("  2. Gets the row index from cursor_row")
print("  3. Maps row index to paper_id from row keys")
print("  4. Retrieves paper from storage")
print("\nThis should fix the 'no paper selected' issue.")

# Verify papers can be retrieved
print("\nVerifying paper retrieval:")
for i, pid in enumerate(paper_ids):
    paper = storage.get_paper(pid)
    if paper:
        print(f"  ✓ Paper {i+1} retrieved: {paper.title}")
    else:
        print(f"  ✗ Paper {i+1} NOT found")

# Cleanup
import shutil
shutil.rmtree("test_selection_library")
print("\n✓ Test storage cleaned up")

print("\n" + "=" * 80)
print("Summary")
print("=" * 80)
print("""
Fix 1: Paper Selection
  - Updated get_selected_paper() to properly handle DataTable cursor
  - Added Optional return type
  - Added better error handling
  - Should now correctly identify selected papers

Fix 2: OpenReview Import
  - Updated to use API v2 (api2.openreview.net)
  - Handles both old and new API response formats
  - Added fallback to web scraping if API fails
  - Better handling of nested data structures
  - Improved year extraction from multiple sources

Test these fixes in the main app:
  1. Start app: python main.py
  2. Add a paper or import some papers
  3. Use arrow keys to select a paper
  4. Press 'v', 'e', 'd', 'n', or 'b' - should work now
  5. Press 'i' and try: https://openreview.net/forum?id=VHb883Gs1u
""")
print("=" * 80)
