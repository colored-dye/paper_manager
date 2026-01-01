"""
Academic Paper Manager - Main TUI Application
"""
from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import (
    Header, Footer, Button, Input, TextArea, Label, 
    DataTable, Tree, Static, Select, ListView, ListItem
)
from textual.screen import Screen, ModalScreen
from textual.binding import Binding
from textual import events
from textual.reactive import reactive
from typing import Optional
from pathlib import Path
import subprocess
import sys
import platform
import tempfile
import os
import json
import pyperclip

from paper_storage import Paper, PaperStorage
from paper_fetcher import PaperFetcher, FetchedPaper
from paper_importer import PaperImporter, ImportedPaper


class ImportFromURLScreen(ModalScreen):
    """Modal screen for importing paper from URL"""
    
    CSS = """
    ImportFromURLScreen {
        align: center middle;
    }
    
    #import_url_dialog {
        width: 80;
        height: auto;
        border: thick $background 80%;
        background: $surface;
        padding: 1;
    }
    """
    
    def __init__(self, storage: PaperStorage):
        super().__init__()
        self.storage = storage
        self.importer = PaperImporter()
    
    def compose(self) -> ComposeResult:
        with Container(id="import_url_dialog"):
            yield Label("Import Paper from URL", id="dialog_title")
            
            yield Label("Supported sources:")
            yield Label("  • arXiv (https://arxiv.org/abs/... or just ID)")
            yield Label("  • OpenReview (https://openreview.net/forum?id=...)")
            yield Label("  • Semantic Scholar (https://semanticscholar.org/paper/...)")
            yield Label("  • General webpages with meta tags")
            
            yield Label("\nEnter URL or arXiv ID:")
            yield Input(placeholder="https://arxiv.org/abs/1706.03762", id="input_url")
            
            yield Label("\nOptions:")
            yield Label("Download PDF automatically?")
            
            with Horizontal(classes="button-row"):
                yield Button("Import", variant="primary", id="btn_import")
                yield Button("Import + Download PDF", variant="success", id="btn_import_pdf")
                yield Button("Cancel", variant="default", id="btn_cancel")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_cancel":
            self.dismiss(None)
        elif event.button.id == "btn_import":
            self.import_paper(download_pdf=False)
        elif event.button.id == "btn_import_pdf":
            self.import_paper(download_pdf=True)
    
    def import_paper(self, download_pdf: bool = False):
        """Import paper from URL"""
        url = self.query_one("#input_url", Input).value.strip()
        
        if not url:
            self.notify("Please enter a URL or arXiv ID", severity="error")
            return
        
        # Show importing message
        self.notify("Importing paper...", severity="information")
        
        # Import metadata
        imported = self.importer.import_from_url(url)
        
        if not imported:
            self.notify("Failed to import paper. Check URL and try again.", severity="error")
            return
        
        # Create Paper object
        paper = Paper(
            id="",
            title=imported.title,
            authors=imported.authors,
            year=imported.year,
            abstract=imported.abstract,
            doi=imported.doi,
            url=imported.url or url,
            categories=[imported.source]  # Use source as initial category
        )
        
        # Download PDF if requested
        pdf_path = None
        if download_pdf and imported.pdf_url:
            import tempfile
            import os
            
            temp_pdf = tempfile.NamedTemporaryFile(delete=False, suffix='.pdf')
            temp_pdf.close()
            
            self.notify("Downloading PDF...", severity="information")
            
            if self.importer.download_pdf(imported.pdf_url, temp_pdf.name):
                pdf_path = temp_pdf.name
                self.notify("PDF downloaded successfully!", severity="information")
            else:
                os.unlink(temp_pdf.name)
                self.notify("Could not download PDF, but metadata imported", severity="warning")
        
        # Add to storage
        paper_id = self.storage.add_paper(paper, pdf_path)
        
        # Clean up temp file
        if pdf_path:
            import os
            try:
                os.unlink(pdf_path)
            except:
                pass
        
        self.dismiss(paper_id)
        self.notify(f"Paper imported successfully from {imported.source}!", severity="information")


class ImportFromURLScreen(ModalScreen):
    """Modal screen for importing paper from URL"""
    
    CSS = """
    ImportFromURLScreen {
        align: center middle;
    }
    
    #import_url_dialog {
        width: 80;
        height: auto;
        border: thick $background 80%;
        background: $surface;
        padding: 1;
    }
    
    .status-label {
        height: auto;
        margin: 1 0;
        color: $text-muted;
    }
    """
    
    def __init__(self, storage: PaperStorage):
        super().__init__()
        self.storage = storage
        self.fetcher = PaperFetcher()
        self.fetched_paper: Optional[FetchedPaper] = None
    
    def compose(self) -> ComposeResult:
        with Container(id="import_url_dialog"):
            yield Label("Import Paper from URL", id="dialog_title")
            
            yield Label("Supported sources: arXiv, OpenReview, Semantic Scholar, DOI, Web pages")
            
            yield Label("URL or DOI:")
            yield Input(placeholder="https://arxiv.org/abs/1706.03762 or 10.1234/...", id="input_url")
            
            yield Label("", id="status_label", classes="status-label")
            
            with Horizontal(classes="button-row"):
                yield Button("Fetch Metadata", variant="primary", id="btn_fetch")
                yield Button("Cancel", variant="default", id="btn_cancel")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_cancel":
            self.dismiss(None)
        elif event.button.id == "btn_fetch":
            self.fetch_and_import()
    
    def fetch_and_import(self):
        """Fetch metadata and import paper"""
        url_input = self.query_one("#input_url", Input).value.strip()
        status_label = self.query_one("#status_label", Label)
        
        if not url_input:
            self.notify("Please enter a URL or DOI", severity="error")
            return
        
        status_label.update("Fetching metadata...")
        
        # Check if it's a DOI
        if url_input.startswith("10.") and "/" in url_input:
            # It's a DOI
            self.fetched_paper = self.fetcher.fetch_from_doi(url_input)
        else:
            # It's a URL
            self.fetched_paper = self.fetcher.fetch_from_url(url_input)
        
        if not self.fetched_paper:
            status_label.update("❌ Failed to fetch metadata. Please check the URL.")
            self.notify("Failed to fetch metadata from this source", severity="error")
            return
        
        status_label.update(f"✓ Found: {self.fetched_paper.title[:50]}...")
        
        # Download PDF if available
        pdf_path = None
        if self.fetched_paper.pdf_url:
            status_label.update("Downloading PDF...")
            
            # Create temporary file
            temp_dir = tempfile.gettempdir()
            pdf_path = os.path.join(temp_dir, f"paper_{self.fetched_paper.title[:20].replace(' ', '_')}.pdf")
            
            if self.fetcher.download_pdf(self.fetched_paper.pdf_url, pdf_path):
                status_label.update("✓ PDF downloaded")
            else:
                pdf_path = None
                status_label.update("⚠ Could not download PDF")
        
        # Create Paper object
        paper = Paper(
            id="",
            title=self.fetched_paper.title,
            authors=self.fetched_paper.authors,
            year=self.fetched_paper.year,
            doi=self.fetched_paper.doi,
            url=self.fetched_paper.url,
            abstract=self.fetched_paper.abstract,
            categories=[self.fetched_paper.source] if self.fetched_paper.source else [],
            bibtex=self.fetched_paper.bibtex
        )
        
        # Add to storage
        paper_id = self.storage.add_paper(paper, pdf_path)
        
        # Clean up temp PDF
        if pdf_path and os.path.exists(pdf_path):
            try:
                os.remove(pdf_path)
            except:
                pass
        
        self.dismiss(paper_id)
        self.notify(f"Paper imported successfully from {self.fetched_paper.source}!", severity="information")


class AddPaperScreen(ModalScreen):
    """Modal screen for adding a new paper"""
    
    CSS = """
    AddPaperScreen {
        align: center middle;
    }
    
    #add_paper_dialog {
        width: 80;
        height: auto;
        border: thick $background 80%;
        background: $surface;
        padding: 1;
    }
    
    .input-row {
        height: auto;
        margin: 1 0;
    }
    
    .button-row {
        height: auto;
        align: center middle;
    }
    """
    
    def __init__(self, storage: PaperStorage):
        super().__init__()
        self.storage = storage
    
    def compose(self) -> ComposeResult:
        with Container(id="add_paper_dialog"):
            yield Label("Add New Paper", id="dialog_title")
            
            yield Label("Title:")
            yield Input(placeholder="Paper title", id="input_title")
            
            yield Label("Authors (comma-separated):")
            yield Input(placeholder="Author1, Author2", id="input_authors")
            
            yield Label("Year:")
            yield Input(placeholder="2024", id="input_year")
            
            yield Label("DOI (optional):")
            yield Input(placeholder="10.1234/example", id="input_doi")
            
            yield Label("URL (optional):")
            yield Input(placeholder="https://...", id="input_url")
            
            yield Label("Categories (comma-separated):")
            yield Input(placeholder="Machine Learning, NLP", id="input_categories")
            
            yield Label("PDF Path (optional):")
            yield Input(placeholder="/path/to/paper.pdf", id="input_pdf")
            
            with Horizontal(classes="button-row"):
                yield Button("Add Paper", variant="primary", id="btn_add")
                yield Button("Cancel", variant="default", id="btn_cancel")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_cancel":
            self.dismiss(None)
        elif event.button.id == "btn_add":
            self.add_paper()
    
    def add_paper(self):
        """Add paper from form data"""
        title = self.query_one("#input_title", Input).value.strip()
        authors_str = self.query_one("#input_authors", Input).value.strip()
        year_str = self.query_one("#input_year", Input).value.strip()
        doi = self.query_one("#input_doi", Input).value.strip() or None
        url = self.query_one("#input_url", Input).value.strip() or None
        categories_str = self.query_one("#input_categories", Input).value.strip()
        pdf_path = self.query_one("#input_pdf", Input).value.strip() or None
        
        if not title or not authors_str or not year_str:
            self.notify("Title, authors, and year are required!", severity="error")
            return
        
        try:
            year = int(year_str)
        except ValueError:
            self.notify("Year must be a number!", severity="error")
            return
        
        authors = [a.strip() for a in authors_str.split(",") if a.strip()]
        categories = [c.strip() for c in categories_str.split(",") if c.strip()]
        
        paper = Paper(
            id="",
            title=title,
            authors=authors,
            year=year,
            doi=doi,
            url=url,
            categories=categories
        )
        
        paper_id = self.storage.add_paper(paper, pdf_path)
        self.dismiss(paper_id)
        self.notify(f"Paper added successfully! ID: {paper_id}", severity="information")


class EditPaperScreen(ModalScreen):
    """Modal screen for editing paper metadata"""
    
    CSS = """
    EditPaperScreen {
        align: center middle;
    }
    
    #edit_paper_dialog {
        width: 80;
        height: auto;
        border: thick $background 80%;
        background: $surface;
        padding: 1;
    }
    """
    
    def __init__(self, storage: PaperStorage, paper: Paper):
        super().__init__()
        self.storage = storage
        self.paper = paper
    
    def compose(self) -> ComposeResult:
        with Container(id="edit_paper_dialog"):
            yield Label(f"Edit Paper: {self.paper.title[:50]}")
            
            yield Label("Title:")
            yield Input(value=self.paper.title, id="input_title")
            
            yield Label("Authors (comma-separated):")
            authors_str = ", ".join(self.paper.authors)
            yield Input(value=authors_str, id="input_authors")
            
            yield Label("Year:")
            yield Input(value=str(self.paper.year), id="input_year")
            
            yield Label("DOI:")
            yield Input(value=self.paper.doi or "", id="input_doi")
            
            yield Label("URL:")
            yield Input(value=self.paper.url or "", id="input_url")
            
            yield Label("Categories (comma-separated):")
            categories_str = ", ".join(self.paper.categories)
            yield Input(value=categories_str, id="input_categories")
            
            yield Label("Flags (comma-separated):")
            flags_str = ", ".join(self.paper.flags)
            yield Input(value=flags_str, id="input_flags")
            
            with Horizontal(classes="button-row"):
                yield Button("Save", variant="primary", id="btn_save")
                yield Button("Cancel", variant="default", id="btn_cancel")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_cancel":
            self.dismiss(False)
        elif event.button.id == "btn_save":
            self.save_paper()
    
    def save_paper(self):
        """Save paper changes"""
        title = self.query_one("#input_title", Input).value.strip()
        authors_str = self.query_one("#input_authors", Input).value.strip()
        year_str = self.query_one("#input_year", Input).value.strip()
        doi = self.query_one("#input_doi", Input).value.strip() or None
        url = self.query_one("#input_url", Input).value.strip() or None
        categories_str = self.query_one("#input_categories", Input).value.strip()
        flags_str = self.query_one("#input_flags", Input).value.strip()
        
        if not title or not authors_str or not year_str:
            self.notify("Title, authors, and year are required!", severity="error")
            return
        
        try:
            year = int(year_str)
        except ValueError:
            self.notify("Year must be a number!", severity="error")
            return
        
        authors = [a.strip() for a in authors_str.split(",") if a.strip()]
        categories = [c.strip() for c in categories_str.split(",") if c.strip()]
        flags = [f.strip() for f in flags_str.split(",") if f.strip()]
        
        self.storage.update_paper(
            self.paper.id,
            title=title,
            authors=authors,
            year=year,
            doi=doi,
            url=url,
            categories=categories,
            flags=flags
        )
        
        self.dismiss(True)
        self.notify("Paper updated successfully!", severity="information")


class NotesScreen(ModalScreen):
    """Modal screen for editing paper notes"""
    
    CSS = """
    NotesScreen {
        align: center middle;
    }
    
    #notes_dialog {
        width: 90;
        height: 30;
        border: thick $background 80%;
        background: $surface;
        padding: 1;
    }
    
    #notes_text {
        height: 1fr;
    }
    """
    
    def __init__(self, storage: PaperStorage, paper: Paper):
        super().__init__()
        self.storage = storage
        self.paper = paper
    
    def compose(self) -> ComposeResult:
        with Container(id="notes_dialog"):
            yield Label(f"Notes for: {self.paper.title[:60]}")
            yield TextArea(text=self.paper.notes, id="notes_text")
            
            with Horizontal(classes="button-row"):
                yield Button("Save", variant="primary", id="btn_save")
                yield Button("Cancel", variant="default", id="btn_cancel")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_cancel":
            self.dismiss()
        elif event.button.id == "btn_save":
            notes = self.query_one("#notes_text", TextArea).text
            self.storage.update_paper(self.paper.id, notes=notes)
            self.dismiss()
            self.notify("Notes saved!", severity="information")


class BibtexScreen(ModalScreen):
    """Modal screen for viewing/copying bibtex"""
    
    CSS = """
    BibtexScreen {
        align: center middle;
    }
    
    #bibtex_dialog {
        width: 80;
        height: 20;
        border: thick $background 80%;
        background: $surface;
        padding: 1;
    }
    
    #bibtex_text {
        height: 1fr;
    }
    """
    
    def __init__(self, paper: Paper):
        super().__init__()
        self.paper = paper
    
    def compose(self) -> ComposeResult:
        with Container(id="bibtex_dialog"):
            yield Label(f"BibTeX for: {self.paper.title[:60]}")
            bibtex = self.paper.generate_bibtex()
            yield TextArea(text=bibtex, id="bibtex_text", read_only=True)
            
            with Horizontal(classes="button-row"):
                yield Button("Copy", variant="success", id="btn_copy")
                yield Button("Close", variant="primary", id="btn_close")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_copy":
            bibtex = self.paper.generate_bibtex()
            try:
                pyperclip.copy(bibtex)
                self.app.notify("BibTeX copied to clipboard!", severity="information")
            except Exception as e:
                self.app.notify(f"Failed to copy: {e}", severity="error")
        elif event.button.id == "btn_close":
            self.dismiss()


class ExportPdfScreen(ModalScreen):
    """Modal screen for PDF export path input"""
    
    CSS = """
    ExportPdfScreen {
        align: center middle;
    }
    
    #export_dialog {
        width: 60;
        height: auto;
        border: thick $background 80%;
        background: $surface;
        padding: 1;
    }
    
    #export_path {
        margin: 1 0;
    }
    """
    
    def __init__(self, paper: Paper):
        super().__init__()
        self.paper = paper
    
    def compose(self) -> ComposeResult:
        with Container(id="export_dialog"):
            yield Label(f"Export PDF: {self.paper.title[:45]}")
            yield Static("Enter output file path:")
            yield Input(
                value=f"{self.paper.id}.pdf",
                id="export_path",
                type="text"
            )
            
            with Horizontal(classes="button-row"):
                yield Button("Export", variant="success", id="btn_export")
                yield Button("Cancel", variant="primary", id="btn_cancel")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_export":
            export_input = self.query_one("#export_path", Input)
            output_path = export_input.value.strip()
            if not output_path:
                self.app.notify("Please enter a file path", severity="warning")
                return
            self.dismiss(output_path)
        elif event.button.id == "btn_cancel":
            self.dismiss(None)


class MetadataScreen(ModalScreen):
    """Modal screen for viewing paper metadata"""
    
    CSS = """
    MetadataScreen {
        align: center middle;
    }
    
    #metadata_dialog {
        width: 90;
        height: auto;
        border: thick $background 80%;
        background: $surface;
        padding: 1;
    }
    
    #metadata_content {
        height: auto;
        width: 100%;
    }
    
    .metadata-field {
        margin: 0 0 1 0;
    }
    
    .metadata-label {
        text-style: bold;
        color: $text-muted;
    }
    """
    
    def __init__(self, paper: Paper):
        super().__init__()
        self.paper = paper
    
    def compose(self) -> ComposeResult:
        with Container(id="metadata_dialog"):
            yield Label(f"Metadata: {self.paper.title[:60]}")
            
            with Container(id="metadata_content"):
                # ID
                yield Static(f"[bold]ID:[/bold] {self.paper.id}", classes="metadata-field")
                
                # Title
                yield Static(f"[bold]Title:[/bold] {self.paper.title}", classes="metadata-field")
                
                # Authors
                authors_str = ", ".join(self.paper.authors) if self.paper.authors else "N/A"
                yield Static(f"[bold]Authors:[/bold] {authors_str}", classes="metadata-field")
                
                # Year
                yield Static(f"[bold]Year:[/bold] {self.paper.year}", classes="metadata-field")
                
                # DOI
                doi_str = self.paper.doi if self.paper.doi else "N/A"
                yield Static(f"[bold]DOI:[/bold] {doi_str}", classes="metadata-field")
                
                # URL
                url_str = self.paper.url if self.paper.url else "N/A"
                yield Static(f"[bold]URL:[/bold] {url_str}", classes="metadata-field")
                
                # Categories
                categories_str = ", ".join(self.paper.categories) if self.paper.categories else "N/A"
                yield Static(f"[bold]Categories:[/bold] {categories_str}", classes="metadata-field")
                
                # Flags
                flags_str = ", ".join(self.paper.flags) if self.paper.flags else "None"
                yield Static(f"[bold]Flags:[/bold] {flags_str}", classes="metadata-field")
                
                # Added Date
                yield Static(f"[bold]Added:[/bold] {self.paper.added_date}", classes="metadata-field")
                
                # PDF
                pdf_str = self.paper.pdf_filename if self.paper.pdf_filename else "No PDF"
                yield Static(f"[bold]PDF:[/bold] {pdf_str}", classes="metadata-field")
            
            with Horizontal(classes="button-row"):
                yield Button("Close", variant="primary", id="btn_close")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn_close":
            self.dismiss()


class PaperManagerApp(App):
    """Academic Paper Manager TUI Application"""
    
    CSS = """
    Screen {
        background: $surface;
    }
    
    #main_container {
        height: 100%;
    }
    
    #sidebar {
        width: 30;
        border-right: solid $primary;
        padding: 1;
    }
    
    #content {
        width: 1fr;
        padding: 1;
    }
    
    #search_bar {
        height: 3;
        margin-bottom: 1;
    }
    
    #paper_table {
        height: 1fr;
    }
    
    #filter_section {
        height: auto;
        margin-bottom: 1;
    }
    
    .filter-row {
        height: auto;
        margin: 1 0;
    }
    
    DataTable {
        height: 100%;
    }
    """
    
    BINDINGS = [
        Binding("a", "add_paper", "Add Paper"),
        Binding("i", "import_url", "Import URL"),
        Binding("d", "delete_paper", "Delete"),
        Binding("e", "edit_paper", "Edit"),
        Binding("v", "view_pdf", "View PDF"),
        Binding("m", "view_metadata", "Metadata"),
        Binding("n", "edit_notes", "Notes"),
        Binding("b", "view_bibtex", "BibTeX"),
        Binding("x", "export_pdf", "Export PDF"),
        Binding("q", "quit", "Quit"),
    ]
    
    def __init__(self):
        super().__init__()
        self.storage = PaperStorage()
        self.current_papers = []
        self.selected_paper_id = None
        # Save config in the paper_library folder
        self.config_file = os.path.join(self.storage.storage_dir, "config.json")
        self.config = self.load_config()
        
        # Set theme from config
        theme_name = self.config.get("theme", "textual-dark")
        self.theme = theme_name
    
    def load_config(self) -> dict:
        """Load configuration from file"""
        if os.path.exists(self.config_file):
            try:
                with open(self.config_file, 'r') as f:
                    return json.load(f)
            except Exception:
                return {"theme": "textual-dark"}
        return {"theme": "textual-dark"}
    
    def save_config(self) -> None:
        """Save configuration to file"""
        try:
            with open(self.config_file, 'w') as f:
                json.dump(self.config, f, indent=2)
        except Exception:
            pass
    
    def set_theme(self, theme_name: str) -> None:
        """Set theme and save preference"""
        self.theme = theme_name
        self.config["theme"] = theme_name
        self.save_config()
        
        # Update the theme indicator in the sidebar
        try:
            theme_label = self.query_one("#theme_indicator", Label)
            theme_label.update(f"Theme: {theme_name}")
        except Exception:
            pass
    
    def watch_theme(self, theme_name: str) -> None:
        """Watch for theme changes and save them"""
        self.config["theme"] = theme_name
        self.save_config()
        
        # Update the theme indicator in the sidebar
        try:
            theme_label = self.query_one("#theme_indicator", Label)
            theme_label.update(f"Theme: {theme_name}")
        except Exception:
            pass
    
    def compose(self) -> ComposeResult:
        yield Header()
        
        with Horizontal(id="main_container"):
            with Vertical(id="sidebar"):
                yield Label("Filters", id="filter_title")
                
                with Container(id="filter_section"):
                    yield Label("Category:")
                    categories = ["All"] + self.storage.get_all_categories()
                    yield Select(
                        [(cat, cat) for cat in categories],
                        value="All",
                        id="category_filter"
                    )
                    
                    yield Label("Flag:")
                    flags = ["All"] + self.storage.get_all_flags()
                    yield Select(
                        [(flag, flag) for flag in flags],
                        value="All",
                        id="flag_filter"
                    )
                    
                    yield Button("Apply Filters", id="btn_filter")
                    yield Button("Clear Filters", id="btn_clear_filters")
                
                yield Label("\nQuick Stats:", id="stats_title")
                yield Label("Total Papers: 0", id="stats_total")
                yield Label("Categories: 0", id="stats_categories")
                yield Label("Flags: 0", id="stats_flags")
                
                yield Label("\nSettings:", id="settings_title")
                yield Label("Theme: textual-dark", id="theme_indicator")
            
            with Vertical(id="content"):
                yield Label("Search:")
                yield Input(placeholder="Search papers...", id="search_input")
                
                yield DataTable(id="paper_table")
        
        yield Footer()
    
    def on_mount(self) -> None:
        """Initialize the application"""
        table = self.query_one("#paper_table", DataTable)
        table.cursor_type = "row"
        table.add_columns("Title", "Authors", "Year", "Categories", "Flags")
        
        self.refresh_table()
        self.update_stats()
        
        # Focus on the table so cursor can be used with arrow keys
        table.focus()
        
        # Update theme indicator to show the actual loaded theme
        try:
            theme_label = self.query_one("#theme_indicator", Label)
            theme_label.update(f"Theme: {self.theme}")
        except Exception:
            pass
    
    def refresh_table(self, papers=None, preserve_cursor=True):
        """Refresh the papers table"""
        if papers is None:
            papers = self.storage.get_all_papers()
        
        self.current_papers = papers
        
        table = self.query_one("#paper_table", DataTable)
        
        # Save current cursor position (paper ID)
        current_paper_id = None
        if preserve_cursor and table.cursor_row >= 0:
            try:
                current_paper = self.get_selected_paper()
                if current_paper:
                    current_paper_id = current_paper.id
            except:
                pass
        
        table.clear()
        
        # Track row index for cursor restoration
        restore_row = 0
        current_row = 0
        
        for paper in papers:
            authors_str = ", ".join(paper.authors[:2])
            if len(paper.authors) > 2:
                authors_str += " et al."
            
            categories_str = ", ".join(paper.categories[:3])
            if len(paper.categories) > 3:
                categories_str += "..."
            
            flags_str = ", ".join(paper.flags)
            
            table.add_row(
                paper.title[:50],
                authors_str[:30],
                str(paper.year),
                categories_str[:30],
                flags_str[:20],
                key=paper.id
            )
            
            # Track which row to restore cursor to
            if current_paper_id and paper.id == current_paper_id:
                restore_row = current_row
            current_row += 1
        
        # Restore cursor position
        if preserve_cursor and current_paper_id and len(papers) > 0:
            try:
                table.move_cursor(row=restore_row)
            except:
                # If restore fails, move to first row
                try:
                    table.move_cursor(row=0)
                except:
                    pass
        elif len(papers) > 0:
            # Move cursor to first row if no previous selection
            try:
                table.move_cursor(row=0)
            except:
                pass
        
        # Ensure table has focus after refresh so cursor is visible and usable
        try:
            table.focus()
        except:
            pass
        
        # Always update stats after refresh
        self.update_stats()
    
    def update_stats(self):
        """Update statistics display"""
        total = len(self.storage.papers)
        categories = len(self.storage.get_all_categories())
        flags = len(self.storage.get_all_flags())
        
        self.query_one("#stats_total", Label).update(f"Total Papers: {total}")
        self.query_one("#stats_categories", Label).update(f"Categories: {categories}")
        self.query_one("#stats_flags", Label).update(f"Flags: {flags}")
    
    def update_filters(self):
        """Update filter dropdown options"""
        try:
            categories = ["All"] + self.storage.get_all_categories()
            flags = ["All"] + self.storage.get_all_flags()
            
            self.query_one("#category_filter", Select).set_options(
                [(cat, cat) for cat in categories]
            )
            self.query_one("#flag_filter", Select).set_options(
                [(flag, flag) for flag in flags]
            )
        except:
            # Ignore if widgets not ready yet
            pass
    
    def on_input_changed(self, event: Input.Changed) -> None:
        """Handle search input changes"""
        if event.input.id == "search_input":
            query = event.value
            papers = self.storage.search_papers(query=query)
            self.refresh_table(papers)
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses"""
        if event.button.id == "btn_filter":
            self.apply_filters()
        elif event.button.id == "btn_clear_filters":
            self.clear_filters()
    
    def on_key(self, event: events.Key) -> None:
        """Handle vim-style navigation and other keys"""
        table = self.query_one("#paper_table", DataTable)
        
        # Only handle j/k navigation when table is focused and has rows
        if table.has_focus and len(table.rows) > 0:
            try:
                current_row = table.cursor_row if table.cursor_row >= 0 else 0
                
                if event.key == "j":
                    # Move cursor down
                    if current_row < len(table.rows) - 1:
                        table.move_cursor(row=current_row + 1)
                        event.prevent_default()
                elif event.key == "k":
                    # Move cursor up
                    if current_row > 0:
                        table.move_cursor(row=current_row - 1)
                        event.prevent_default()
            except Exception:
                pass
    
    def apply_filters(self):
        """Apply category and flag filters"""
        category = self.query_one("#category_filter", Select).value
        flag = self.query_one("#flag_filter", Select).value
        
        category = None if category == "All" else category
        flag = None if flag == "All" else flag
        
        papers = self.storage.search_papers(category=category, flag=flag)
        self.refresh_table(papers)
    
    def clear_filters(self):
        """Clear all filters"""
        self.query_one("#category_filter", Select).value = "All"
        self.query_one("#flag_filter", Select).value = "All"
        self.query_one("#search_input", Input).value = ""
        self.refresh_table()
    
    def get_selected_paper(self) -> Optional[Paper]:
        """Get currently selected paper"""
        table = self.query_one("#paper_table", DataTable)
        
        # Ensure table has data
        if len(table.rows) == 0:
            return None
        
        try:
            # Ensure table is focused so cursor is properly tracked
            if not table.has_focus:
                table.focus()
            
            # Get cursor position
            cursor_row = table.cursor_row
            
            # If cursor_row is invalid, default to 0
            if cursor_row < 0:
                cursor_row = 0
            
            # If cursor_row is beyond our rows, use last row
            if cursor_row >= len(table.rows):
                cursor_row = len(table.rows) - 1
            
            # Get the row at the cursor position
            # Convert to list since we need indexed access
            row_keys = list(table.rows.keys())
            
            if cursor_row < len(row_keys):
                row_key = row_keys[cursor_row]
                # RowKey objects contain the actual key value
                # We need to get the value, not convert to string
                paper_id = row_key.value if hasattr(row_key, 'value') else str(row_key)
                paper = self.storage.get_paper(paper_id)
                if paper:
                    return paper
            
            # Fallback: try first row if something went wrong
            if len(row_keys) > 0:
                first_key = row_keys[0]
                paper_id = first_key.value if hasattr(first_key, 'value') else str(first_key)
                return self.storage.get_paper(paper_id)
            
            return None
            
        except Exception:
            return None
    
    async def action_add_paper(self) -> None:
        """Add a new paper"""
        result = await self.push_screen(AddPaperScreen(self.storage))
        if result:
            self.refresh_table(preserve_cursor=False)
            self.update_filters()
    
    async def action_import_url(self) -> None:
        """Import a paper from URL"""
        result = await self.push_screen(ImportFromURLScreen(self.storage))
        if result:
            self.refresh_table(preserve_cursor=False)
            self.update_filters()
    
    async def action_delete_paper(self) -> None:
        """Delete selected paper"""
        paper = self.get_selected_paper()
        if not paper:
            self.notify("No paper selected. Use arrow keys to select a paper.", severity="warning")
            return
        self.storage.delete_paper(paper.id)
        self.notify(f"Deleted: {paper.title}", severity="warning")
        self.refresh_table(preserve_cursor=False)  # Don't preserve since we deleted it
        self.update_filters()
    
    async def action_edit_paper(self) -> None:
        """Edit selected paper"""
        paper = self.get_selected_paper()
        if not paper:
            self.notify("No paper selected. Use arrow keys to select a paper.", severity="warning")
            return
        result = await self.push_screen(EditPaperScreen(self.storage, paper))
        if result:
            self.refresh_table(preserve_cursor=True)
            self.update_filters()
    
    def action_view_pdf(self) -> None:
        """View PDF of selected paper"""
        paper = self.get_selected_paper()
        if not paper:
            self.notify("No paper selected. Use arrow keys to select a paper.", severity="warning")
            return
        
        pdf_path = self.storage.get_pdf_path(paper.id)
        if not pdf_path:
            self.notify("No PDF available for this paper", severity="warning")
            return
        
        # Open PDF with system default viewer
        try:
            system = platform.system()
            if system == "Darwin":  # macOS
                subprocess.Popen(["open", str(pdf_path)])
            elif system == "Windows":
                subprocess.Popen(["start", str(pdf_path)], shell=True)
            else:  # Linux
                subprocess.Popen(["xdg-open", str(pdf_path)])
            
            self.notify(f"Opening PDF: {paper.title}", severity="information")
        except Exception as e:
            self.notify(f"Error opening PDF: {e}", severity="error")
    
    async def action_edit_notes(self) -> None:
        """Edit notes for selected paper"""
        paper = self.get_selected_paper()
        if not paper:
            self.notify("No paper selected. Use arrow keys to select a paper.", severity="warning")
            return
        await self.push_screen(NotesScreen(self.storage, paper))
        self.refresh_table(preserve_cursor=True)
    
    async def action_view_bibtex(self) -> None:
        """View BibTeX for selected paper"""
        paper = self.get_selected_paper()
        if not paper:
            self.notify("No paper selected. Use arrow keys to select a paper.", severity="warning")
            return
        await self.push_screen(BibtexScreen(paper))
    
    async def action_view_metadata(self) -> None:
        """View metadata for selected paper"""
        paper = self.get_selected_paper()
        if not paper:
            self.notify("No paper selected. Use arrow keys to select a paper.", severity="warning")
            return
        await self.push_screen(MetadataScreen(paper))
    
    def action_export_pdf(self) -> None:
        """Export PDF of selected paper"""
        paper = self.get_selected_paper()
        if not paper:
            self.notify("No paper selected. Use arrow keys to select a paper.", severity="warning")
            return
        
        if not paper.pdf_filename:
            self.notify("No PDF available for this paper", severity="warning")
            return
        
        # Show export path dialog with callback
        def handle_export_result(output_path):
            if output_path is None:
                return  # User cancelled
            
            success = self.storage.export_pdf(paper.id, output_path)
            
            if success:
                self.notify(f"PDF exported to: {output_path}", severity="information")
            else:
                self.notify("Failed to export PDF", severity="error")
        
        screen = ExportPdfScreen(paper)
        self.push_screen(screen, callback=handle_export_result)


def main():
    app = PaperManagerApp()
    app.run()


if __name__ == "__main__":
    main()
