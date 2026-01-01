# Changelog

All notable changes to the Academic Paper Manager project are documented here.

## [1.1.1] - 2024-01-01

### Fixed
- **Paper Selection Bug (v2)** - Completely rewrote paper selection logic
  - Changed from list indexing to iterator-based approach
  - Now properly iterates through `table.rows.keys()` to match cursor position
  - Fixed "no paper selected" error even when cursor was on a paper
  - Added better error messages: "Use arrow keys to select a paper"
  - All operations (view, edit, delete, notes, bibtex, export) now work correctly
  
- **Stats Update Bug** - Fixed Quick Stats not updating after operations
  - `refresh_table()` now automatically calls `update_stats()`
  - Added `update_filters()` method to update category/flag dropdowns
  - All operations now update stats and filters automatically
  - Stats update without needing to reopen app
  
### Improved
- **Cursor Preservation** - Enhanced table refresh behavior
  - Cursor position preserved after edit/notes operations
  - Cursor moves to first row after add operations
  - Cursor moves to next row after delete operations
  - Better user experience with consistent navigation
  
- **User Feedback** - Better error messages throughout
  - Specific guidance when no paper selected
  - Clear instructions to use arrow keys
  - Informative notifications for all operations

### Technical Details
- Modified `main.py`:
  - Rewrote `get_selected_paper()` method (iterator-based)
  - Enhanced `refresh_table()` with cursor preservation
  - Added `update_filters()` method
  - Updated all action methods for consistency
- Added `test_fixes_v2.py`: Comprehensive verification tests
- Updated `BUGFIXES.md`: Detailed v2 fix documentation

---

## [1.1.0] - 2024-01-01

### Fixed
- **Paper Selection Bug** - Fixed "no paper selected" error when cursor was on a paper
  - Updated `get_selected_paper()` to properly handle Textual DataTable cursor
  - Added `Optional` return type for better type safety
  - Improved error handling with try-catch blocks
  - All operations (view, edit, delete, notes, bibtex) now work correctly
  
- **OpenReview Import** - Fixed import failures for OpenReview papers
  - Updated to use OpenReview API v2 (with v1 fallback)
  - Added support for nested data structures in API responses
  - Improved year extraction from multiple sources (tmdate, cdate, venue)
  - Added web scraping fallback when API fails
  - Successfully imports papers like `https://openreview.net/forum?id=VHb883Gs1u`

### Technical Details
- Modified `main.py`: `get_selected_paper()` method
- Modified `paper_fetcher.py`: `fetch_from_openreview()` method
- Added `test_fixes.py`: Verification script for bug fixes
- Added `BUGFIXES.md`: Comprehensive documentation of fixes

### Testing
- Created automated test script to verify both fixes
- Manual testing checklist provided in BUGFIXES.md
- Both fixes backward compatible with existing data

---

## [1.0.0] - 2024-01-01

### Added - Initial Release

#### Core Features
- **Paper Management**
  - Add new papers with comprehensive metadata
  - Import papers from URLs (arXiv, OpenReview, Semantic Scholar, DOI, web pages)
  - Edit existing papers
  - Delete papers with confirmation
  - Search papers by title or author

- **Metadata Support**
  - Title, authors, year (required)
  - DOI, URL, abstract (optional)
  - Custom BibTeX entries
  - Added date tracking
  - Notes field

- **Organization**
  - Multiple flags per paper (important, interesting, to-read, etc.)
  - Multiple categories per paper
  - Hierarchical category support
  - Filter by category or flag
  - Real-time search

- **Citation Management**
  - Automatic BibTeX generation from metadata
  - View and copy BibTeX entries
  - Export all citations to .bib file
  - Custom BibTeX support

- **PDF Management**
  - Store PDFs with automatic ZIP compression (5-20% size reduction)
  - View PDFs in system default viewer
  - Export PDFs to any location
  - Automatic download during import

- **Notes System**
  - Full-text notes for each paper
  - Rich text editor (TextArea)
  - Persistent storage

- **Import from URL**
  - arXiv: Automatic metadata from arXiv API
  - OpenReview: Conference submissions and reviews
  - Semantic Scholar: Academic search engine
  - DOI/CrossRef: Universal identifier lookup
  - Web pages: HTML meta tag parsing

#### User Interface
- Modern TUI built with Textual
- Keyboard-driven navigation
- Modal dialogs for operations
- Split-pane layout (sidebar + main content)
- Real-time filtering and search
- Statistics dashboard

#### Keyboard Shortcuts
- `a` - Add paper manually
- `i` - Import paper from URL
- `e` - Edit selected paper
- `d` - Delete selected paper
- `v` - View PDF in system viewer
- `n` - Edit notes
- `b` - View BibTeX citation
- `x` - Export PDF to file
- `q` - Quit application
- `↑/↓` - Navigate papers

#### Command Line Tools
- **batch_import.py** - Import multiple papers at once
- **import_urls.py** - Import from URLs via CLI
- **utils.py** - Advanced utilities
  - Generate statistics
  - Export to various formats
  - Find duplicates
  - Backup library
  - Clean temporary files

#### Storage
- JSON-based metadata storage
- ZIP compression for PDFs
- Unique paper IDs (MD5 hash)
- Efficient file organization

#### Documentation
- **README.md** - Comprehensive user guide
- **QUICKSTART.md** - 5-minute getting started
- **IMPORT_GUIDE.md** - URL import documentation
- **FEATURES.md** - Feature checklist
- **PROJECT_OVERVIEW.md** - Technical overview
- **URL_IMPORT_IMPLEMENTATION.md** - Import feature details

#### Dependencies
- textual >= 0.47.0 - TUI framework
- requests >= 2.31.0 - HTTP requests
- beautifulsoup4 >= 4.12.0 - HTML parsing
- lxml >= 4.9.0 - XML parsing

#### Platform Support
- Linux
- macOS
- Windows

#### Code Statistics
- Total lines: ~2500+
- Main application: ~860 lines
- Storage backend: ~200 lines
- Paper fetcher: ~450 lines
- Utilities: ~500 lines
- Documentation: ~1500+ lines

---

## Version History

- **v1.1.0** (2024-01-01) - Bug fixes: paper selection & OpenReview import
- **v1.0.0** (2024-01-01) - Initial release with full feature set

---

## Future Roadmap

### Planned Features
- [ ] PubMed support for biomedical papers
- [ ] IEEE Xplore integration
- [ ] ACM Digital Library support
- [ ] Full-text PDF search
- [ ] Citation graph visualization
- [ ] Cloud synchronization
- [ ] Browser extension
- [ ] Web interface option
- [ ] Multi-user collaboration
- [ ] Advanced statistics and analytics

### Under Consideration
- [ ] Reference manager export (EndNote, Zotero)
- [ ] Automatic related paper suggestions
- [ ] Reading time estimates
- [ ] PDF annotation support
- [ ] Mobile app
- [ ] AI-powered paper summarization

---

## Contributing

Contributions are welcome! Areas for improvement:
- Additional paper source integrations
- UI/UX enhancements
- Performance optimizations
- Documentation improvements
- Bug reports and fixes

---

## License

This project is provided as-is for educational and research purposes.

---

## Acknowledgments

- Built with [Textual](https://github.com/Textualize/textual) - Modern Python TUI framework
- Paper metadata from:
  - [arXiv API](https://arxiv.org/help/api)
  - [OpenReview API](https://openreview.net)
  - [Semantic Scholar API](https://www.semanticscholar.org/product/api)
  - [CrossRef API](https://www.crossref.org/documentation/retrieve-metadata/)

---

## Support

For issues, questions, or suggestions:
- Check documentation in the project folder
- Review BUGFIXES.md for common issues
- Run test_fixes.py to verify installation

---

**Current Version: 1.1.0**
**Last Updated: 2024-01-01**
