# 🔍 GitHub Actions Test Failure - Debug Guide

**Status:** Tests failing on GitHub Actions despite passing locally  
**Date:** October 18, 2025

---

## 🎯 Need Your Help

To fix this, I need to see the actual error message from GitHub Actions.

### How to Get Error Details:

1. **Go to your PR:**
   - https://github.com/Jeanthedon/-6-parlay-lock/pulls

2. **Click on the failing test:**
   - Click on "Details" next to the red ❌

3. **Find the error message:**
   - Scroll through the logs
   - Look for red error text
   - Copy the error message

4. **Tell me:**
   - What's the error message?
   - Which test is failing?
   - What line/file does it mention?

---

## 🔧 Common GitHub Actions Issues

### Issue 1: Import Path Problems
**Error looks like:**
```
ModuleNotFoundError: No module named 'models'
ImportError: cannot import name 'Leg'
```

**Fix:**
```python
# Add to workflow before running tests
export PYTHONPATH="${PYTHONPATH}:${GITHUB_WORKSPACE}"
```

### Issue 2: Missing Environment Variables
**Error looks like:**
```
KeyError: 'SOME_VAR'
FileNotFoundError: data/config.json
```

**Fix:**
Add environment variables or create missing files in workflow.

### Issue 3: Dependency Issues
**Error looks like:**
```
AttributeError: module 'pandas' has no attribute 'X'
TypeError: unexpected keyword argument
```

**Fix:**
Pin specific dependency versions in requirements.txt.

### Issue 4: File Permissions
**Error looks like:**
```
PermissionError: [Errno 13] Permission denied
```

**Fix:**
Add chmod commands to workflow.

### Issue 5: Test Discovery
**Error looks like:**
```
Ran 0 tests
No tests found
```

**Fix:**
Adjust test discovery pattern or PYTHONPATH.

---

## 🚀 Quick Fixes to Try

### Option 1: See Actual Error (RECOMMENDED)
**Tell me the error message and I'll fix it immediately.**

### Option 2: Add Debug Info to Workflow
I can update the workflow to print more diagnostic info.

### Option 3: Simplify Tests
Remove complex tests temporarily to isolate the issue.

### Option 4: Skip CI/CD for Now
Disable the checks and use the system without CI/CD.

---

## 📋 What I Need From You

**Copy and paste the error from GitHub Actions. Look for:**

```
Example error format:
❌ test (3.10) — Failed
  Error: ModuleNotFoundError: No module named 'models'
  File "tests/test_core_system.py", line 5, in <module>
    from models.parlay import Leg
```

Or:

```
FAILED tests/test_core_system.py::TestClass::test_name
AssertionError: expected X but got Y
```

---

## 💬 Tell Me

**Which of these best describes the error?**

**a)** "ImportError" or "ModuleNotFoundError"  
**b)** "FileNotFoundError" - can't find data files  
**c)** "AttributeError" - dependency issue  
**d)** "AssertionError" - test logic failed  
**e)** "No tests found" - test discovery issue  
**f)** Other - I'll paste the actual error

---

## 🔍 Alternative: Check Locally with Same Python Version

```bash
# Test with Python 3.10 specifically
python3.10 run_tests.py

# Or test with Python 3.11
python3.11 run_tests.py

# Or test with Python 3.12
python3.12 run_tests.py
```

If any of these fail locally, that's the problem!

---

## ⚡ Quick Diagnostic Commands

Run these and tell me the output:

```bash
# Check Python versions available
which python3.10 python3.11 python3.12

# Check if models directory exists
ls -la models/

# Check if tests can import models
cd tests && python3 -c "from models.parlay import Leg; print('OK')"

# Check test file structure
ls -la tests/
```

---

**Copy the error message from GitHub Actions and I'll fix it immediately!** 🔧
