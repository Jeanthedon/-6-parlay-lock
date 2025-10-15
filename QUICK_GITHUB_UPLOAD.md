# 🚀 Quick GitHub Upload Reference

## 🎯 FASTEST METHOD (Automated Script)

```bash
./upload_to_github.sh
```

**What it does:**
- ✅ Initializes git repository
- ✅ Checks for sensitive files (API keys, passwords)
- ✅ Adds all files to git
- ✅ Creates initial commit
- ✅ Adds GitHub remote
- ✅ Guides you through creating the repo
- ✅ Pushes to GitHub

**You'll need:**
- GitHub username
- Repository name (default: `6-parlay-lock`)
- Repository created on GitHub (script will guide you)

---

## 🖥️ MANUAL METHOD (Command Line)

### Step 1: Initialize Git
```bash
cd "/Volumes/Million Plug/6 parlay lock "
git init
git add .
git commit -m "Initial commit: 6 Parlay Lock System"
```

### Step 2: Create GitHub Repository
1. Go to: **https://github.com/new**
2. Repository name: `6-parlay-lock`
3. **DO NOT** initialize with README
4. Click "Create repository"

### Step 3: Push to GitHub
```bash
# Replace YOUR_USERNAME with your GitHub username
git remote add origin https://github.com/YOUR_USERNAME/6-parlay-lock.git
git branch -M main
git push -u origin main
```

---

## 🎨 EASIEST METHOD (GitHub Desktop GUI)

### Step 1: Install
Download from: **https://desktop.github.com/**

### Step 2: Add Repository
1. Open GitHub Desktop
2. **File → Add Local Repository**
3. Choose: `/Volumes/Million Plug/6 parlay lock `
4. Click "create a repository" if prompted

### Step 3: Publish
1. Click **"Publish repository"** (top right)
2. Name: `6-parlay-lock`
3. Description: Optional
4. Choose: Public or Private
5. Click **"Publish Repository"**

✅ Done! Repository is now on GitHub.

---

## 🔒 Pre-Upload Security Checklist

**VERIFY before uploading:**
- [ ] No API keys in files
- [ ] No passwords in config files
- [ ] No personal betting records with real money amounts
- [ ] `.env` file is in `.gitignore`
- [ ] `secrets.json` (if any) is in `.gitignore`

**Quick security scan:**
```bash
# Check for potential secrets
grep -r "api_key" . --exclude-dir=.git
grep -r "password" . --exclude-dir=.git
grep -r "secret" . --exclude-dir=.git
```

---

## 📦 What Will Be Uploaded

### ✅ Included
- **Core System** (~10 Python files): Main parlay system, bias tracker, override engine, etc.
- **Pressure Testing** (6 files): NFL props tester, load generator, monitor, config
- **Documentation** (10+ files): README, STATUS, guides, philosophy
- **Data Files**: Sample NFL/MLB data, configuration files
- **Config**: `requirements.txt`, `.gitignore`, `LICENSE`

### ❌ Excluded (via .gitignore)
- Python cache (`__pycache__/`)
- Virtual environments (`venv/`, `env/`)
- IDE settings (`.vscode/`, `.idea/`)
- Environment variables (`.env`)
- Temporary files (`*.tmp`, `*.log`)
- macOS system files (`.DS_Store`)

---

## 🎯 After Upload - Quick Wins

### 1. Verify Upload
Visit: `https://github.com/YOUR_USERNAME/6-parlay-lock`

### 2. Add Topics (for discoverability)
**Settings → Topics → Add:**
- `sports-betting`
- `parlay`
- `nfl`
- `mlb`
- `python`
- `pandas`
- `load-testing`
- `pressure-testing`

### 3. Enable Features
- ✅ Issues (bug reports)
- ✅ Discussions (Q&A)
- ✅ Wiki (extended docs)

### 4. Update Description
**Settings → Description:**
```
Professional sports betting parlay system with zero overlap, automatic bias detection, and comprehensive NFL props pressure testing framework (10-25k RPS).
```

---

## 🚨 Troubleshooting

### "Authentication failed"
**Solution:** Use Personal Access Token instead of password
1. Go to: https://github.com/settings/tokens
2. Generate new token (classic)
3. Select scopes: `repo` (all)
4. Copy token
5. Use token as password when prompted

### "Repository already exists"
**Solution A - Force push (overwrites remote):**
```bash
git push -u origin main --force
```

**Solution B - Pull first (merges):**
```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

### "File too large"
**Solution:** Check and exclude large files
```bash
# Find large files (>50MB)
find . -type f -size +50M

# Add to .gitignore if needed
echo "large_file.csv" >> .gitignore
git rm --cached large_file.csv
git commit -m "Remove large file"
```

---

## 📞 Need Help?

**Full Guide:** See `GITHUB_UPLOAD_GUIDE.md` (200+ lines, comprehensive)

**GitHub Docs:** https://docs.github.com/en/get-started

**Questions?** Create an issue after upload!

---

## 🎉 Quick Comparison

| Method | Time | Difficulty | Best For |
|--------|------|------------|----------|
| **Automated Script** | 2 min | ⭐ Easy | First-time users |
| **Manual (CLI)** | 3 min | ⭐⭐ Medium | Developers |
| **GitHub Desktop** | 1 min | ⭐ Easiest | Non-technical users |

**Recommendation:** Use automated script (`./upload_to_github.sh`) for guided setup!
