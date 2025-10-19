# 🚨 SECURITY INCIDENT - GITHUB API KEY EXPOSED

**Date:** October 15, 2025
**Status:** KEY EXPOSED IN CHAT - IMMEDIATE ACTION REQUIRED

## 🔴 IMMEDIATE ACTIONS (DO NOW!)

### 1. Revoke the Exposed Key
**Go to GitHub immediately:**
1. Visit: https://github.com/settings/tokens
2. Find the token ending in `...3c0`
3. Click **"Delete"** or **"Revoke"**
4. Confirm deletion

⚠️ **DO THIS NOW** before continuing!

---

### 2. Create New Token (Securely)

**Steps:**
1. Go to: https://github.com/settings/tokens
2. Click **"Generate new token"** → **"Generate new token (classic)"**
3. Note: `6-parlay-lock-upload`
4. Expiration: 30 days (or custom)
5. Select scopes:
   - ✅ `repo` (Full control of private repositories)
6. Click **"Generate token"**
7. **COPY TOKEN IMMEDIATELY** (you won't see it again)

---

### 3. Store Token Securely (DO NOT COMMIT!)

**Option A: Use git credential manager (recommended)**
```bash
# macOS - Use Keychain
git config --global credential.helper osxkeychain

# When you push, you'll be prompted for:
# Username: YOUR_GITHUB_USERNAME
# Password: PASTE_NEW_TOKEN_HERE

# Git will store it securely in macOS Keychain
```

**Option B: Use .env file (local only)**
```bash
# Create .env file (already in .gitignore)
echo "GITHUB_TOKEN=your_new_token_here" > .env

# Verify it won't be committed
git status  # Should NOT show .env
```

**Option C: Use GitHub CLI**
```bash
gh auth login
# Follow prompts to authenticate securely
```

---

## ❌ NEVER DO THIS

### DON'T:
- ❌ Share API keys in chat/email/Slack
- ❌ Commit tokens to git repositories
- ❌ Paste keys in public forums
- ❌ Store keys in plain text files
- ❌ Use the same key for multiple purposes
- ❌ Keep expired/unused tokens active

### DO:
- ✅ Use environment variables (`.env`)
- ✅ Use git credential managers
- ✅ Use GitHub CLI authentication
- ✅ Revoke unused/old tokens regularly
- ✅ Use short expiration times (30-90 days)
- ✅ Use fine-grained tokens when possible

---

## 🔧 Fix Your Git Push

### After Creating New Token:

**Method 1: GitHub CLI (Easiest)**
```bash
# Authenticate with GitHub CLI
gh auth login

# Follow prompts:
# - GitHub.com
# - HTTPS
# - Yes (authenticate Git with GitHub credentials)
# - Login with a web browser (or paste token)

# Then push
git push -u origin main
```

**Method 2: HTTPS with Token**
```bash
# macOS will prompt for credentials
git push -u origin main

# Enter:
# Username: YOUR_GITHUB_USERNAME
# Password: YOUR_NEW_TOKEN (not your GitHub password!)

# Git will remember credentials in Keychain
```

**Method 3: Update Remote to Use Token**
```bash
# Update remote URL (replace placeholders)
git remote set-url origin https://YOUR_USERNAME:YOUR_NEW_TOKEN@github.com/YOUR_USERNAME/6-parlay-lock.git

# Push
git push -u origin main

# ⚠️ NOTE: This puts token in .git/config (local only, but not recommended)
```

---

## 🔍 Security Audit Checklist

After resolving:
- [x] Key found in codebase? **NO** ✅
- [ ] Old token revoked on GitHub?
- [ ] New token generated?
- [ ] New token stored securely?
- [ ] Git credential manager configured?
- [ ] `.env` in `.gitignore`? **YES** ✅
- [ ] Successfully pushed to GitHub?

---

## 📚 Learn More

**GitHub Token Security:**
- https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/creating-a-personal-access-token

**Git Credential Storage:**
- https://git-scm.com/book/en/v2/Git-Tools-Credential-Storage

**GitHub CLI:**
- https://cli.github.com/manual/gh_auth_login

---

## 🎯 Next Steps

1. ✅ Revoke exposed token (https://github.com/settings/tokens)
2. ✅ Create new token with `repo` scope
3. ✅ Configure git credential helper: `git config --global credential.helper osxkeychain`
4. ✅ Push to GitHub: `git push -u origin main` (will prompt for credentials)
5. ✅ Verify upload successful
6. ✅ Delete this security incident file (or keep for reference)

---

**Status:** Waiting for you to revoke old token and create new one.

**ETA to resolution:** 3 minutes

**Risk Level:** 🟡 MEDIUM (key exposed but no damage yet if revoked quickly)

---

## 💡 Pro Tips

### Use Fine-Grained Tokens (New GitHub Feature)
1. Go to: https://github.com/settings/tokens?type=beta
2. More secure - limit to specific repositories
3. Better audit trail
4. Automatic expiration

### Use SSH Instead of HTTPS (Alternative)
```bash
# Generate SSH key
ssh-keygen -t ed25519 -C "your_email@example.com"

# Add to GitHub: https://github.com/settings/keys

# Change remote to SSH
git remote set-url origin git@github.com:YOUR_USERNAME/6-parlay-lock.git

# No more tokens needed!
```

---

**Remember:** API keys are like passwords. Treat them with extreme care! 🔐
