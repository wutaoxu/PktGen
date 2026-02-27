# Skill: Manual GUI Testing with Regression Prevention

## Description
Execute manual testing on GUI applications by running main.py, monitoring runtime errors, classifying bugs, and creating regression tests to prevent recurrence.

## When to Use
- After refactoring GUI code
- Before releasing new features
- When investigating intermittent GUI crashes
- To validate widget lifecycle changes

## Testing Workflow

### Step 1: Execute Manual Test
```bash
# Run without timeout to allow full user interaction
python src/main.py
```

**Monitor for:**
- TclError exceptions (tkinter widget issues)
- AttributeError on widget access
- TypeError in field collection
- Geometry manager conflicts

### Step 2: Error Classification
Before fixing, classify the bug:

**NEW** - Never seen before in any version
- Characteristics: Unexpected error in new functionality
- Action: Create new regression test

**REINTRODUCED** - Appeared during current refactoring
- Characteristics: Was fixed before, now reappears
- Action: Strengthen existing regression test, add defensive checks

**REPEATED** - Known issue, not fully fixed
- Characteristics: Same error as before, partial fix
- Action: Reopen issue, create more comprehensive test

### Step 3: Bug Analysis Checklist

#### For TclError: bad window path name
- [ ] Check if widget destroyed before access
- [ ] Verify `winfo_exists()` checks present
- [ ] Review resize handler lifecycle
- [ ] Add try/except blocks for widget access

#### For TclError: geometry manager conflict
- [ ] Identify mixed pack()/grid() usage
- [ ] Check container widget state
- [ ] Convert to single geometry manager

#### For TypeError: unexpected keyword argument
- [ ] Verify field collection logic
- [ ] Check PROTOCOL_ACCEPTED_FIELDS whitelist
- [ ] Validate field name mappings

### Step 4: Fix Priority
1. **CRITICAL** - GUI crashes immediately
   - Stop release, fix immediately
   - Add comprehensive regression test

2. **HIGH** - Functionality broken
   - Fix before next test round
   - Add targeted regression test

3. **MEDIUM** - Edge cases
   - Document, fix in next iteration
   - Add test if time permits

### Step 5: Create Regression Test

For each fixed bug, add to `test_regression.py`:

```python
def test_bug_xxx_description(self):
    """BUG-XXX: Brief description of the bug
    
    Regression test for: Error message or behavior
    Fixed in: commit_hash
    """
    # Arrange: Set up conditions that triggered bug
    
    # Act: Execute the problematic operation
    
    # Assert: Verify bug is fixed
```

### Step 6: Add Defensive Programming

Add guards for widget lifecycle issues:

```python
def safe_widget_access(widget, operation):
    """Safely access widget with existence check"""
    try:
        if widget.winfo_exists():
            return operation()
    except tk.TclError:
        pass  # Widget destroyed
    return None
```

## Success Criteria
- [ ] main.py runs without TclError exceptions
- [ ] All GUI interactions complete successfully
- [ ] New regression test passes
- [ ] Previous regression tests still pass
- [ ] Bug classification documented in commit message

## Example Bug Registry Entry

```python
BUG_REGISTRY = {
    "BUG-001": {
        "description": "GUI layout manager conflict",
        "error": "TclError: cannot use geometry manager grid inside...",
        "root_cause": "Mixed pack() and grid() in same container",
        "files_affected": ["field_manager.py", "layout.py", "main_window.py"],
        "classification": "REINTRODUCED",
        "fix_strategy": "Convert all pack() to grid() consistently"
    }
}
```

## Related Files
- src/tests/test_regression.py
- src/gui/fields/field_manager.py
- src/gui/fields/layout.py
- src/gui/main_window.py
- src/core/config.py
