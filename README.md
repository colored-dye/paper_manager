# Academic Paper Manager

A feature-rich Terminal User Interface (TUI) application for managing academic papers, built with Python and Textual.

## Features

### Core Features
1. **Paper Management**
   - Add new papers with metadata
   - **Import papers from URLs** (arXiv, OpenReview, Semantic Scholar, web pages)
   - Edit existing papers
   - Delete papers
   - Search papers by title or author

2. **Metadata Support**
   - Title, authors, year
   - DOI and URL
   - Custom BibTeX entries
   - Abstract storage
   - Added date tracking

3. **Organization**
   - Flag papers (important, interesting, not interesting, etc.)
   - Categorize with nested categories
   - Filter by category or flag
   - Search across all metadata

4. **Citation Management**
   - Automatic BibTeX generation
   - View and copy BibTeX entries
   - Custom BibTeX support

5. **PDF Management**
   - Store PDFs with automatic compression (ZIP)
   - View PDFs in system default viewer
   - Export PDFs to any location
   - Efficient storage with compressed archives

6. **Notes**
   - Add and edit notes for each paper
   - Full-text note editor

## Installation

### Requirements
- Python 3.8 or higher
- pip package manager

### Setup

1. Clone or download the project:
```bash
cd paper_manager
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Starting the Application

Run the application:
```bash
python main.py
```

### Keyboard Shortcuts

| Key | Action | Description |
|-----|--------|-------------|
| `a` | Add Paper | Open dialog to add a new paper |
| `i` | Import URL | Import paper from URL (arXiv, etc.) |
| `e` | Edit | Edit selected paper's metadata |
| `d` | Delete | Delete selected paper |
| `v` | View PDF | Open PDF in system viewer |
| `n` | Notes | Edit notes for selected paper |
| `b` | BibTeX | View BibTeX citation |
| `x` | Export | Export PDF to current directory |
| `q` | Quit | Exit application |
| `↑/↓` | Navigate | Move through paper list |

### Adding a Paper

**Method 1: Manual Entry**

1. Press `a` to open the "Add Paper" dialog
2. Fill in the required fields:
   - **Title** (required)
   - **Authors** (required, comma-separated)
   - **Year** (required)
   - **DOI** (optional)
   - **URL** (optional)
   - **Categories** (optional, comma-separated)
   - **PDF Path** (optional, full path to PDF file)
3. Press "Add Paper" button

Example:
```
Title: Attention Is All You Need
Authors: Vaswani, Shazeer, Parmar, Uszkoreit, Jones, Gomez, Kaiser, Polosukhin
Year: 2017
Categories: Deep Learning, NLP, Transformers
```

**Method 2: Import from URL** ⭐ NEW

1. Press `i` to open the "Import from URL" dialog
2. Enter one of:
   - Full arXiv URL: `https://arxiv.org/abs/1706.03762`
   - arXiv ID only: `1706.03762`
   - OpenReview URL: `https://openreview.net/forum?id=...`
   - Semantic Scholar URL: `https://semanticscholar.org/paper/...`
   - Any webpage with paper metadata
3. Choose:
   - **Import** - Import metadata only
   - **Import + Download PDF** - Import and download PDF automatically
4. Paper is added automatically with all available metadata!

**Supported Import Sources:**
- ✅ arXiv (all formats)
- ✅ OpenReview
- ✅ Semantic Scholar
- ✅ General web pages (with meta tags)

See `URL_IMPORT_GUIDE.md` for detailed documentation.

### Organizing Papers

**Categories:**
- Use comma-separated values when adding/editing
- Examples: "Machine Learning, Computer Vision", "NLP, Transformers"
- Filter by category in the sidebar

**Flags:**
- Add flags when editing a paper
- Common flags: "important", "interesting", "to-read", "read", "not-interesting"
- Filter by flag in the sidebar

### Searching Papers

1. Use the search bar at the top
2. Search matches against:
   - Paper titles
   - Author names
3. Combines with category/flag filters

### PDF Management

**Adding PDFs:**
- Provide full path to PDF when adding paper
- PDFs are automatically compressed to save space
- Original PDFs can remain in their location

**Viewing PDFs:**
- Select a paper with PDF
- Press `v` to view
- Opens in system default PDF viewer

**Exporting PDFs:**
- Select a paper with PDF
- Press `x` to export
- Exports to current directory as `{paper_id}.pdf`

### Generating Citations

1. Select a paper
2. Press `b` to view BibTeX
3. The citation is automatically generated from metadata
4. You can also set custom BibTeX when editing a paper

Example auto-generated BibTeX:
```bibtex
@article{Vaswani2017,
  title = {Attention Is All You Need},
  author = {Vaswani and Shazeer and Parmar and Uszkoreit and Jones and Gomez and Kaiser and Polosukhin},
  year = {2017},
  doi = {10.48550/arXiv.1706.03762},
}
```

## Data Storage

### Directory Structure
```
paper_library/
├── metadata.json          # Paper metadata database
├── pdfs/                  # Compressed PDF storage
│   ├── abc123def456.pdf.zip
│   └── ...
└── temp/                  # Temporary PDF extraction for viewing
```

### Backup
- All data is stored in `paper_library/` directory
- To backup: copy entire `paper_library/` folder
- To restore: replace `paper_library/` folder

### Storage Efficiency
- PDFs are compressed using ZIP (typically 5-20% size reduction)
- Metadata stored in efficient JSON format
- Unique paper IDs prevent duplicates

## Advanced Usage

### Batch Import
You can create a Python script to batch import papers:

```python
from paper_storage import Paper, PaperStorage

storage = PaperStorage()

papers = [
    {
        "title": "Paper 1",
        "authors": ["Author A", "Author B"],
        "year": 2023,
        "categories": ["Category1"],
        "pdf_path": "/path/to/paper1.pdf"
    },
    # ... more papers
]

for paper_data in papers:
    pdf_path = paper_data.pop("pdf_path", None)
    paper = Paper(id="", **paper_data)
    storage.add_paper(paper, pdf_path)
```

### Custom Categories
Create a hierarchical system using naming:
- "ML/Deep Learning/CNNs"
- "ML/Deep Learning/RNNs"
- "ML/Traditional/SVM"

Then filter by partial matches like "ML/Deep Learning"

### Exporting Metadata
```python
from paper_storage import PaperStorage
import json

storage = PaperStorage()
papers = storage.get_all_papers()

# Export to JSON
with open("papers_export.json", "w") as f:
    json.dump([asdict(p) for p in papers], f, indent=2)
```

## Troubleshooting

### PDF Won't Open
- Ensure system has a PDF viewer installed
- Check PDF file permissions
- Verify PDF was successfully imported

### Import Errors
- Ensure `textual` is installed: `pip install textual`
- Check Python version: `python --version` (requires 3.8+)

### Storage Issues
- Check disk space
- Verify write permissions in application directory
- Ensure `paper_library/` folder is not corrupted

## Development

### Project Structure
```
paper_manager/
├── main.py               # Main TUI application
├── paper_storage.py      # Storage backend and data models
├── requirements.txt      # Python dependencies
└── README.md            # This file
```

### Extending the Application

**Adding new flags:**
Just use them when editing papers - they're automatically tracked

**Adding new metadata fields:**
1. Update `Paper` dataclass in `paper_storage.py`
2. Update add/edit screens in `main.py`
3. Update table display if needed

**Custom storage:**
Modify `PaperStorage` class to use different backends (SQLite, PostgreSQL, etc.)

## License

This project is provided as-is for educational and research purposes.

## Contributing

Feel free to fork and modify this application for your needs. Suggestions for improvements:
- Cloud synchronization
- DOI auto-fetch metadata
- Full-text PDF search
- Citation graph visualization
- Multiple PDF versions per paper
- Reference management export (EndNote, Zotero)
