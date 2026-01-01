# Quick Start Guide - Academic Paper Manager

## Installation (1 minute)

```bash
# Install dependencies
pip install textual

# Or use the requirements file
pip install -r requirements.txt
```

## First Run (30 seconds)

```bash
# Start the application
python main.py
```

You'll see:
- A header with the application name
- A sidebar with filters
- A main area with search bar and paper table
- A footer with keyboard shortcuts

## Add Your First Paper (2 minutes)

**Method 1: Import from URL** ⭐ FASTEST

1. **Press `i`** to open "Import from URL" dialog

2. **Enter a URL or arXiv ID:**
   ```
   https://arxiv.org/abs/1706.03762
   
   OR just the arXiv ID:
   1706.03762
   ```

3. **Choose import option:**
   - Click "Import" for metadata only
   - Click "Import + Download PDF" to get the PDF too

4. **Done!** Paper is automatically added with:
   - Title
   - Authors
   - Year
   - Abstract
   - PDF link

**Method 2: Manual Entry**

1. **Press `a`** to open "Add Paper" dialog

2. **Fill in the fields:**
   ```
   Title: Attention Is All You Need
   Authors: Vaswani, Shazeer, Parmar
   Year: 2017
   Categories: Deep Learning, NLP
   PDF Path: (leave empty or provide path to PDF)
   ```

3. **Press Enter** or click "Add Paper"

4. **See your paper** appear in the table!

## Basic Operations

| What you want to do | Key | Details |
|---------------------|-----|---------|
| Add a paper | `a` | Opens add dialog |
| Import from URL | `i` | Auto-fetch from arXiv, etc. |
| Navigate papers | `↑` `↓` | Move through list |
| Edit paper | `e` | Edit selected paper |
| Delete paper | `d` | Delete selected paper |
| View PDF | `v` | Opens in system viewer |
| Add notes | `n` | Add/edit research notes |
| Get BibTeX | `b` | View citation |
| Export PDF | `x` | Save to current dir |
| Search | Type in search box | Filters as you type |
| Quit | `q` | Exit application |

## Import Sample Papers (Optional)

```bash
# Import 4 example papers
python batch_import.py import

# Then start the app
python main.py
```

## Common Workflows

### Workflow 0: Quick Import from arXiv ⭐ NEW
1. Find paper on arXiv
2. Copy URL or just the ID (e.g., 1706.03762)
3. Press `i` in app
4. Paste URL
5. Click "Import + Download PDF"
6. Done! Paper added with full metadata and PDF

### Workflow 1: Building Your Library
1. Press `a` to add papers one by one (or `i` for URL import)
2. Include PDF paths when available
3. Tag with categories: "ML", "CV", "NLP", etc.
4. Flag important papers: "important", "to-read"

### Workflow 2: Reading Papers
1. Search for paper by topic
2. Press `v` to view PDF
3. Press `n` to add notes while reading
4. Add flag "read" when done

### Workflow 3: Writing Papers
1. Search for relevant papers
2. Press `b` to get BibTeX
3. Copy to your .bib file
4. Continue research!

### Workflow 4: Organization
1. Use categories: "ML/Vision", "ML/NLP", "Theory"
2. Use flags: "foundational", "recent", "to-read", "cited"
3. Filter by category or flag in sidebar
4. Search within filtered results

## Tips & Tricks

### Efficient Categorization
Use hierarchical categories:
```
ML/Vision/Object Detection
ML/Vision/Segmentation
ML/NLP/Transformers
Theory/Optimization
```

### Useful Flags
```
important        - Must read papers
foundational     - Key papers in the field
to-read          - Reading list
read             - Already read
interesting      - Worth exploring
cited-in-paper   - Papers you've cited
methodology      - Methods to remember
```

### Quick Search
Search is instant - just start typing:
- Paper titles
- Author names
- Combines with filters

### Backup Your Library
```bash
# Backup
cp -r paper_library paper_library_backup

# Or just copy metadata
cp paper_library/metadata.json metadata_backup.json
```

## Keyboard Shortcuts Reference

```
a - Add paper
e - Edit paper
d - Delete paper
v - View PDF
n - Notes
b - BibTeX
x - Export PDF
q - Quit

↑/↓ - Navigate
Tab - Move between fields
Enter - Confirm
Esc - Cancel
```

## What's Stored Where

```
paper_library/
├── metadata.json              # All paper metadata
├── pdfs/                      # Compressed PDFs
│   └── *.pdf.zip
└── temp/                      # Temporary files
```

## Next Steps

1. ✓ Add your papers
2. ✓ Organize with categories and flags
3. ✓ Use for research and citations
4. ✓ Export PDFs when needed
5. ✓ Add notes as you read

## Need Help?

- Check README.md for detailed documentation
- Use `batch_import.py` for examples
- All data is stored locally in `paper_library/`

Happy researching! 📚
