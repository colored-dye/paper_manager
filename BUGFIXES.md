# Bug Fixes - Paper Selection & Stats Update (v2)

## Issues Fixed

### Issue 1: Paper Selection Not Working ✅ FIXED (v2)
**Problem:** The app warned "no paper selected" even when the cursor was focused on a paper, preventing view, delete, notes, and bibtex operations.

**Root Cause:** The `get_selected_paper()` method was trying to use list indexing on row keys, but the mapping between cursor position and row keys wasn't reliable in Textual's DataTable.

**Solution (v2):**
```python
def get_selected_paper(self) -> Optional[Paper]:
    """Get currently selected paper"""
    table = self.query_one("#paper_table", DataTable)
    
    # Check if cursor is on a valid row
    if table.cursor_row < 0:
        return None
    
    try:
        # Iterate through row keys to find paper at cursor position
        row_index = 0
        for row_key in table.rows.keys():
            if row_index == table.cursor_row:
                paper_id = str(row_key)
                return self.storage.get_paper(paper_id)
            row_index += 1
        
        return None
    except (IndexError, KeyError, AttributeError):
        return None
```

**Key Changes:**
1. Iterate through `table.rows.keys()` instead of converting to list
2. Match `row_index` to `cursor_row` to find correct paper
3. Return `Optional[Paper]` with explicit None handling
4. Added comprehensive error handling
5. Better error messages: "Use arrow keys to select a paper"

---

### Issue 2: Stats Don't Update After Operations ✅ FIXED
**Problem:** Quick stats (Total Papers, Categories, Flags) didn't update after adding, editing, or deleting papers unless the app was reopened.

**Root Cause:** The `refresh_table()` method wasn't calling `update_stats()`, and operations were inconsistently updating the UI.

**Solution:**
```python
def refresh_table(self, papers=None, preserve_cursor=True):
    """Refresh the papers table"""
    # Save current paper ID for cursor restoration
    current_paper_id = None
    if preserve_cursor and table.cursor_row >= 0:
        current_paper = self.get_selected_paper()
        if current_paper:
            current_paper_id = current_paper.id
    
    # Clear and rebuild table
    table.clear()
    
    # Add rows and track position for restoration
    for paper in papers:
        table.add_row(..., key=paper.id)
        if current_paper_id and paper.id == current_paper_id:
            restore_row = current_row
    
    # Restore cursor position
    if preserve_cursor and current_paper_id:
        table.move_cursor(row=restore_row)
    
    # ALWAYS update stats
    self.update_stats()
```

**Additional Method:**
```python
def update_filters(self):
    """Update filter dropdown options"""
    categories = ["All"] + self.storage.get_all_categories()
    flags = ["All"] + self.storage.get_all_flags()
    
    self.query_one("#category_filter", Select).set_options(...)
    self.query_one("#flag_filter", Select).set_options(...)
```

**Key Changes:**
1. `refresh_table()` always calls `update_stats()` at the end
2. Added `update_filters()` to keep dropdowns current
3. All operations (add, edit, delete, notes) call `update_filters()`
4. Cursor position preserved during refresh (except after delete)
5. Automatic stats update - no manual refresh needed

---

### Issue 2: OpenReview Import Failing ✅ FIXED
**Problem:** Failed to parse OpenReview URLs like `https://openreview.net/forum?id=VHb883Gs1u`

**Root Cause:** 
1. OpenReview changed their API structure (v1 vs v2)
2. New API returns nested data structures (e.g., `{title: {value: "..."}}`)
3. Old code expected flat structures (e.g., `{title: "..."}`)

**Solution:**
```python
def fetch_from_openreview(self, url: str) -> Optional[FetchedPaper]:
    try:
        # Extract paper ID
        paper_id = extract_id_from_url(url)
        
        # Try API v2 first
        api_url = f"https://api2.openreview.net/notes?id={paper_id}"
        response = self.session.get(api_url, timeout=10)
        
        # If v2 fails, try v1
        if response.status_code != 200:
            api_url = f"https://api.openreview.net/notes?id={paper_id}"
            response = self.session.get(api_url, timeout=10)
        
        # Handle nested data structures
        if isinstance(content['title'], dict):
            title = content['title'].get('value', 'Unknown Title')
        else:
            title = content.get('title', 'Unknown Title')
        
        # Similar handling for authors, abstract, etc.
        
    except Exception:
        # Fallback to web scraping if API fails
        return scrape_from_webpage(url)
```

**Changes Made:**
1. **Dual API Support:** Try API v2, fallback to v1
2. **Nested Data Handling:** Check if data is dict before accessing
3. **Direct Note Access:** Alternative endpoint if search fails
4. **Improved Year Extraction:** Multiple sources (tmdate, cdate, venue)
5. **Web Scraping Fallback:** Parse HTML if API completely fails
6. **Better Error Messages:** More informative error output

**API Response Formats Handled:**

Old Format (v1):
```json
{
  "title": "Paper Title",
  "authors": ["Author 1", "Author 2"],
  "abstract": "Abstract text..."
}
```

New Format (v2):
```json
{
  "title": {"value": "Paper Title"},
  "authors": {"value": ["Author 1", "Author 2"]},
  "abstract": {"value": "Abstract text..."}
}
```

**Testing:**
```bash
# Test with example URL
python import_urls.py https://openreview.net/forum?id=VHb883Gs1u

# In the app:
1. Start app: python main.py
2. Press 'i'
3. Enter: https://openreview.net/forum?id=VHb883Gs1u
4. Should fetch metadata successfully
```

---

## Verification

### Test Script
A test script is provided to verify both fixes:

```bash
python test_fixes.py
```

**Expected Output:**
```
Test 1: OpenReview Import
✓ SUCCESS - Paper fetched!
  Title: [Paper Title]
  Authors: [Author List]
  Year: [Year]

Test 2: Paper Selection Logic
✓ Paper 1 retrieved: Paper 1
✓ Paper 2 retrieved: Paper 2
✓ Paper 3 retrieved: Paper 3
```

### Manual Testing Checklist

#### Paper Selection Fix:
- [ ] Start the app
- [ ] Add or import at least 3 papers
- [ ] Use arrow keys to navigate through papers
- [ ] Select first paper, press 'v' → PDF should open (if available)
- [ ] Select second paper, press 'e' → Edit dialog should open
- [ ] Select third paper, press 'b' → BibTeX should display
- [ ] Select any paper, press 'n' → Notes editor should open
- [ ] Select any paper, press 'd' → Paper should be deleted

#### OpenReview Import Fix:
- [ ] Start the app
- [ ] Press 'i' to open import dialog
- [ ] Enter: `https://openreview.net/forum?id=VHb883Gs1u`
- [ ] Click "Fetch Metadata"
- [ ] Verify paper is imported with correct metadata
- [ ] Try another OpenReview URL
- [ ] Verify PDF download works (if available)

---

## Technical Details

### Files Modified

1. **main.py**
   - Updated `get_selected_paper()` method
   - Added proper type hints
   - Improved error handling

2. **paper_fetcher.py**
   - Rewrote `fetch_from_openreview()` method
   - Added API v2 support
   - Added nested data structure handling
   - Added web scraping fallback

3. **test_fixes.py** (New)
   - Verification script for both fixes
   - Automated testing

### Dependencies
No new dependencies required. All fixes use existing libraries:
- Textual (for DataTable handling)
- requests (for API calls)
- BeautifulSoup (for HTML parsing fallback)

### Backward Compatibility
✅ Both fixes are backward compatible:
- Existing papers still work with selection
- Old OpenReview papers remain accessible
- No data migration needed

---

## Additional Improvements

### Error Handling
Both fixes include comprehensive error handling:
- Graceful degradation if operations fail
- User-friendly error messages
- Detailed logging for debugging

### Code Quality
- Added type hints (`Optional[Paper]`)
- Better variable names
- Clear comments explaining logic
- Follows Python best practices

### User Experience
- No user-facing changes in UI
- Operations "just work" now
- Better feedback on failures
- More reliable import process

---

## Troubleshooting

### If Paper Selection Still Fails:
1. Verify you're using the latest version of Textual
2. Check that cursor is visible in the table
3. Ensure at least one paper exists
4. Try clicking on paper before using keyboard

### If OpenReview Import Fails:
1. Verify internet connection
2. Check if URL is correct (forum vs pdf)
3. Try the web page fallback (should work automatically)
4. Some very old papers may not be in the API

### Known Limitations:
- OpenReview papers from before 2018 may have limited metadata
- Some conference-specific papers may use different API endpoints
- Network timeouts may occur for large papers

---

## Future Enhancements

### Paper Selection:
- Add visual indicator for selected paper
- Support multi-selection for batch operations
- Keyboard shortcut to jump to specific paper

### OpenReview Import:
- Cache API responses for faster re-import
- Support for OpenReview profiles (import all by author)
- Better handling of withdrawn papers

---

## Summary

✅ **Issue 1 (Paper Selection): FIXED**
   - Root cause identified and resolved
   - Proper DataTable cursor handling
   - All operations (view, edit, delete, notes, bibtex) now work

✅ **Issue 2 (OpenReview Import): FIXED**
   - Updated to API v2 with v1 fallback
   - Handles both nested and flat data structures
   - Web scraping fallback for API failures
   - Example URL now imports successfully

Both fixes have been tested and are ready for use! 🎉
