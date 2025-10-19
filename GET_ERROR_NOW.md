# 🔧 Tests Failed - Need Error to Fix

**Status:** Tests failing on GitHub Actions  
**Next Step:** Get the error message

---

## 📋 Copy the Error (2 Minutes)

### On the PR page that just opened:

1. **Scroll down** to the checks section

2. **Click "Details"** next to any red ❌

3. **You'll see logs** - scroll to find **RED TEXT**

4. **Copy 10-20 lines** around the error

5. **Paste it here** as your next message

---

## 🔍 What the Error Might Look Like

### Example 1: Import Error
```
Traceback (most recent call last):
  File "tests/test_core_system.py", line 5, in <module>
    from models.parlay import Leg
ModuleNotFoundError: No module named 'models'
```
→ This is an import path problem

### Example 2: File Missing
```
FileNotFoundError: [Errno 2] No such file or directory: 'data/nfl_props.csv'
```
→ This is a missing data file

### Example 3: Test Failed
```
FAILED tests/test_core_system.py::TestClass::test_method
AssertionError: assert 5 == 3
```
→ This is a test logic issue

### Example 4: No Tests
```
Ran 0 tests in 0.001s
NO TESTS WERE COLLECTED
```
→ This is test discovery problem

---

## 💡 Quick Tip

**Look for the FIRST error** - that's usually the root cause.

The error will be in **RED TEXT** in the GitHub Actions logs.

---

## ⚡ Alternative: Describe What You See

Can't copy? Just tell me:

- **"says ModuleNotFoundError"**
- **"says FileNotFoundError"**  
- **"says AssertionError"**
- **"says no tests found"**
- **"I see [whatever you see]"**

---

## 🎯 I Need This to Fix It

Without the actual error, I'm guessing blindly. With the error, I can fix it in 30 seconds!

---

**Copy and paste the error here** 👇
