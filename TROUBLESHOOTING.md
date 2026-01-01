# Troubleshooting Guide

## Common Issues and Solutions

### Issue: "No paper selected" when trying operations

**Symptoms:**
- You see papers in the table
- You've used arrow keys to navigate
- But pressing v/e/d/n/b shows "No paper selected"

**Solutions:**

1. **Make sure cursor is visible:**
   - The selected row should be highlighted
   - Use ↑/↓ arrow keys to move cursor
   - The cursor might not be initialized - press ↓ then ↑

2. **Check you have papers:**
   ```bash
   # If table is empty, add a paper first
   Press 'a' to add manually
   OR
   Press 'i' to import from URL
   ```

3. **Try clicking first:**
   - Click on a paper row with mouse
   - Then try keyboard shortcuts

4. **Restart if needed:**
   - Press 'q' to quit
   - Run `python main.py` again
   - The fix in v1.1.1 should prevent this issue

**What was fixed:**
- v1.1.1 completely rewrote paper selection logic
- Now properly maps cursor position to paper ID
- Should work reliably in all cases

---

### Issue: Stats don't update after operations

**Symptoms:**
- You add/edit/delete papers
- But "Total Papers", "Categories", "Flags" don't change
- Stats only update after restarting app

**Solution:**
✅ **FIXED in v1.1.1** - This should no longer happen!

The stats now update automatically after:
- Adding papers (press 'a' or 'i')
- Editing papers (press 'e')
- Deleting papers (press 'd')
- Editing notes (press 'n')

If stats still don't update:
1. Make sure you're running the latest version
2. Check that operations complete successfully (watch for notifications)
3. Try pressing 'q' and restarting the app

---

### Issue: OpenReview import fails

**Symptoms:**
- Press 'i' and enter OpenReview URL
- Get error: "Failed to fetch metadata"

**Solutions:**

1. **Check URL format:**
   ```
   ✓ Correct: https://openreview.net/forum?id=VHb883Gs1u
   ✓ Correct: https://openreview.net/pdf?id=VHb883Gs1u
   ✗ Wrong: openreview.net/forum?id=VHb883Gs1u (missing https://)
   ```

2. **Check internet connection:**
   - The app needs internet to fetch metadata
   - Try opening the URL in your browser first

3. **Try alternative:**
   - Some very old papers may not be in the API
   - Try adding manually with 'a' instead

**What was fixed:**
- v1.1.0 updated to OpenReview API v2
- Now handles both old and new paper formats
- Added fallback to web scraping

---

### Issue: Can't view/export PDF

**Symptoms:**
- Select a paper
- Press 'v' (view) or 'x' (export)
- Get "No PDF available"

**Reasons:**

1. **PDF wasn't added:**
   - If you added paper manually, you need to provide PDF path
   - If imported from URL, not all sources have PDFs

2. **PDF import failed:**
   - Download might have failed during import
   - Check notifications for error messages

**Solutions:**

1. **Add PDF to existing paper:**
   ```bash
   # You'll need to edit the paper storage directly
   # Or delete and re-import with PDF
   ```

2. **Download manually:**
   - Go to paper's URL (from web browser)
   - Download PDF
   - Add new paper with PDF path

3. **Check if open access:**
   - Not all papers have open PDFs
   - arXiv papers always have PDFs
   - Published papers may be paywalled

---

### Issue: Search/filter not working

**Symptoms:**
- Type in search box, no results
- Change filters, nothing happens

**Solutions:**

1. **Click "Apply Filters" button:**
   - After changing category/flag dropdowns
   - Button is in the sidebar

2. **Clear filters:**
   - Click "Clear Filters" button
   - This resets everything

3. **Check search terms:**
   - Search looks in titles and authors only
   - Case-insensitive
   - Partial matches work

**Examples:**
```
"transformer" → finds "Attention Is All You Need"
"vaswani" → finds papers by Vaswani
"BERT" → finds BERT paper
```

---

### Issue: Cursor jumps after operations

**Symptoms:**
- You edit a paper
- Cursor moves to different paper

**Expected Behavior (v1.1.1):**
- After **edit/notes**: Cursor stays on same paper
- After **add/import**: Cursor moves to first row (new paper)
- After **delete**: Cursor stays at same position (next paper)

This is intentional and helps navigation!

---

### Issue: App crashes on startup

**Symptoms:**
- Run `python main.py`
- Get error or crash

**Solutions:**

1. **Check Python version:**
   ```bash
   python --version
   # Should be 3.8 or higher
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Check for corrupt data:**
   ```bash
   # Backup and remove library
   mv paper_library paper_library_backup
   python main.py
   # If it works, your data was corrupted
   ```

4. **Check error message:**
   - ImportError → missing dependency
   - FileNotFoundError → wrong directory
   - SyntaxError → wrong Python version

---

### Issue: Keyboard shortcuts don't work

**Symptoms:**
- Press 'a', 'i', 'e', etc.
- Nothing happens

**Solutions:**

1. **Make sure focus is on app:**
   - Click anywhere in the terminal window
   - The app should be in focus

2. **Check if modal is open:**
   - Close any open dialogs first
   - Press Escape to close

3. **Try alternative:**
   - Some terminals may intercept keys
   - Try different key combinations

**Reference:**
```
a - Add paper
i - Import from URL
e - Edit paper
d - Delete paper
v - View PDF
n - Notes
b - BibTeX
x - Export PDF
q - Quit
↑/↓ - Navigate
```

---

### Issue: Categories/flags not showing

**Symptoms:**
- Added categories/flags to papers
- Don't see them in filters

**Solutions:**

1. **Check if saved:**
   - After editing, watch for "Paper updated" notification
   - Stats should update automatically (v1.1.1)

2. **Reload:**
   - Press 'q' to quit
   - Run `python main.py` again

3. **Check format:**
   - Use comma-separated values
   - Example: "AI, ML, Deep Learning"
   - No extra quotes needed

---

## General Troubleshooting Steps

1. **Check version:**
   ```bash
   # Look for version in CHANGELOG.md
   # Current: v1.1.1
   ```

2. **Run tests:**
   ```bash
   python test_fixes_v2.py
   # Should show all tests passing
   ```

3. **Check data:**
   ```bash
   ls paper_library/
   # Should see: metadata.json, pdfs/, temp/
   ```

4. **Backup and reset:**
   ```bash
   # Backup your data
   cp -r paper_library paper_library_backup
   
   # Remove and restart
   rm -rf paper_library
   python main.py
   ```

5. **Check permissions:**
   ```bash
   # Make sure you can write to directory
   touch paper_library/test.txt
   rm paper_library/test.txt
   ```

---

## Getting Help

If issues persist:

1. **Check documentation:**
   - README.md - Full user guide
   - BUGFIXES.md - Known issues and fixes
   - CHANGELOG.md - Version history

2. **Run diagnostic:**
   ```bash
   python test_fixes_v2.py
   # Shows status of key features
   ```

3. **Provide details:**
   - What version? (check CHANGELOG.md)
   - What operation? (add/edit/delete/view/etc)
   - Error message?
   - Steps to reproduce?

---

## Quick Fixes Summary

| Problem | Quick Fix |
|---------|-----------|
| "No paper selected" | Use arrow keys, click paper, or restart app |
| Stats don't update | Fixed in v1.1.1 - update to latest version |
| OpenReview import fails | Check URL format, internet connection |
| Can't view PDF | Check if PDF was added during import |
| Search doesn't work | Type in search box, press Enter |
| Filters don't work | Click "Apply Filters" button |
| Cursor jumps | Expected behavior in v1.1.1 for better UX |
| App crashes | Check Python version, install dependencies |
| Keys don't work | Click app window for focus |
| Missing categories/flags | Check format, save properly |

---

**Most issues fixed in v1.1.1! Update to latest version.**
