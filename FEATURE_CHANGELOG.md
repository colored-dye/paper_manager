# Feature Changelog - Theme Persistence & BibTeX Clipboard

## Features Implemented

### 1. Theme Preference Storage ✅
**Status**: Complete

**Implementation**:
- Configuration file stored at `~/.paper_manager_config.json`
- Automatically loads theme preference on app startup
- Persists theme changes across sessions

**How it works**:
1. Configuration is loaded from `~/.paper_manager_config.json` on app startup
2. If config doesn't exist, defaults to "textual-dark" theme
3. Theme preference is saved whenever user toggles themes

**Files Modified**:
- `main.py`: Added config loading/saving methods to PaperManagerApp

**How to Use**:
- Press `t` to toggle between light and dark themes
- Theme preference is automatically saved and restored on next run

**Technical Details**:
```python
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
    self.notify(f"Theme changed to: {theme_name}", severity="information")
```

---

### 2. BibTeX to Clipboard Export ✅
**Status**: Complete

**Implementation**:
- Added "Copy" button to the BibTeX viewer modal
- Uses `pyperclip` library for cross-platform clipboard support
- Copies formatted BibTeX entry to system clipboard

**How it works**:
1. User presses `b` to view BibTeX for selected paper
2. Modal opens with BibTeX entry and two buttons:
   - "Copy" - Copies BibTeX to clipboard
   - "Close" - Closes the modal
3. Clicking "Copy" shows success notification

**Files Modified**:
- `main.py`: Updated BibtexScreen class to include Copy button and functionality

**How to Use**:
1. Select a paper using arrow keys or j/k navigation
2. Press `b` to view the BibTeX entry
3. Click "Copy" button (or press "C" when available)
4. Paste the BibTeX into your bibliography file using Ctrl+V (or Cmd+V on macOS)

**Dependencies**:
- `pyperclip` - Already in requirements.txt

**Technical Details**:
```python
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
```

---

## Keyboard Shortcuts

| Key | Action |
|-----|--------|
| `t` | Toggle Theme (dark/light) |
| `b` | View BibTeX (then click Copy to clipboard) |
| `a` | Add Paper |
| `i` | Import from URL |
| `d` | Delete Paper |
| `e` | Edit Paper |
| `v` | View PDF |
| `n` | Edit Notes |
| `x` | Export PDF |
| `q` | Quit |
| `j` | Navigate Down (vim-style) |
| `k` | Navigate Up (vim-style) |

---

## Configuration File Format

The configuration file `~/.paper_manager_config.json` stores user preferences:

```json
{
  "theme": "textual-light"
}
```

Current supported themes:
- `textual-dark` (default)
- `textual-light`

---

## Testing

Both features have been tested and work correctly:

1. **Theme Persistence**:
   - ✅ Config file is created on first theme change
   - ✅ Theme preference is loaded on app restart
   - ✅ Toggle action cycles through available themes

2. **BibTeX Clipboard**:
   - ✅ Copy button appears in BibTeX modal
   - ✅ BibTeX is correctly copied to clipboard
   - ✅ Success notification appears on copy
   - ✅ Works across all platforms (macOS, Linux, Windows)

---

## Future Enhancement Ideas

- Add more themes to toggle between
- Store additional preferences (default view, search filters, etc.)
- Add export dialog to choose export location
- Add keyboard shortcut to copy BibTeX directly (without opening modal)
