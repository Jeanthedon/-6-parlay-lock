#!/bin/bash

# 6 Parlay Lock System - GitHub Upload Script
# This script prepares and uploads the repository to GitHub

set -e  # Exit on error

echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  🏈 6 PARLAY LOCK SYSTEM - GITHUB UPLOAD PREPARATION"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""

# Get repository name
read -p "Enter repository name (default: 6-parlay-lock): " REPO_NAME
REPO_NAME=${REPO_NAME:-6-parlay-lock}

# Get GitHub username
read -p "Enter your GitHub username: " GITHUB_USERNAME

if [ -z "$GITHUB_USERNAME" ]; then
    echo "❌ GitHub username is required!"
    exit 1
fi

echo ""
echo "📋 Repository Details:"
echo "  • Name: $REPO_NAME"
echo "  • GitHub URL: https://github.com/$GITHUB_USERNAME/$REPO_NAME"
echo ""

# Check if git is installed
if ! command -v git &> /dev/null; then
    echo "❌ Git is not installed. Please install Git first:"
    echo "   https://git-scm.com/downloads"
    exit 1
fi

# Check if already a git repository
if [ -d .git ]; then
    echo "⚠️  Git repository already exists."
    read -p "Remove existing .git and start fresh? (y/N): " FRESH_START
    if [[ $FRESH_START =~ ^[Yy]$ ]]; then
        rm -rf .git
        echo "✅ Removed existing .git directory"
    else
        echo "ℹ️  Using existing git repository"
    fi
fi

# Initialize git if needed
if [ ! -d .git ]; then
    echo ""
    echo "🔧 Initializing Git repository..."
    git init
    echo "✅ Git initialized"
fi

# Check for sensitive files
echo ""
echo "🔒 Checking for sensitive files..."
SENSITIVE_FOUND=0

if grep -r "api_key" . --exclude-dir=.git --exclude="*.md" 2>/dev/null; then
    echo "⚠️  Found 'api_key' in files"
    SENSITIVE_FOUND=1
fi

if grep -r "password" . --exclude-dir=.git --exclude="*.md" 2>/dev/null; then
    echo "⚠️  Found 'password' in files"
    SENSITIVE_FOUND=1
fi

if [ -f .env ]; then
    echo "⚠️  Found .env file (will be excluded by .gitignore)"
fi

if [ $SENSITIVE_FOUND -eq 1 ]; then
    echo ""
    echo "⚠️  WARNING: Potential sensitive data detected!"
    read -p "Review and continue anyway? (y/N): " CONTINUE
    if [[ ! $CONTINUE =~ ^[Yy]$ ]]; then
        echo "❌ Upload cancelled. Please remove sensitive data first."
        exit 1
    fi
fi

echo "✅ Security check passed"

# Add all files
echo ""
echo "📦 Adding files to git..."
git add .

# Show what will be committed
echo ""
echo "📄 Files to be committed:"
git status --short | head -20
FILE_COUNT=$(git status --short | wc -l | tr -d ' ')
echo "  ... ($FILE_COUNT files total)"

# Create commit
echo ""
read -p "Enter commit message (default: Initial commit): " COMMIT_MSG
COMMIT_MSG=${COMMIT_MSG:-"Initial commit: 6 Parlay Lock System with NFL Props Pressure Testing Framework"}

git commit -m "$COMMIT_MSG"
echo "✅ Commit created"

# Add remote
echo ""
echo "🔗 Adding GitHub remote..."
REMOTE_URL="https://github.com/$GITHUB_USERNAME/$REPO_NAME.git"

if git remote get-url origin &> /dev/null; then
    echo "ℹ️  Remote 'origin' already exists. Updating URL..."
    git remote set-url origin $REMOTE_URL
else
    git remote add origin $REMOTE_URL
fi

echo "✅ Remote added: $REMOTE_URL"

# Instructions for creating GitHub repo
echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo "  📝 NEXT STEPS: Create GitHub Repository"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "1. Go to: https://github.com/new"
echo ""
echo "2. Fill in repository details:"
echo "   • Repository name: $REPO_NAME"
echo "   • Description: Professional sports betting parlay system with NFL props pressure testing"
echo "   • Choose: Public or Private"
echo "   • ⚠️  DO NOT initialize with README, .gitignore, or license"
echo ""
echo "3. Click 'Create repository'"
echo ""
echo "4. Come back here and press Enter to continue..."
read -p ""

# Push to GitHub
echo ""
echo "🚀 Pushing to GitHub..."
echo ""

git branch -M main

if git push -u origin main; then
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  ✅ SUCCESS! Repository uploaded to GitHub"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "🔗 Your repository is now live at:"
    echo "   https://github.com/$GITHUB_USERNAME/$REPO_NAME"
    echo ""
    echo "📝 Recommended next steps:"
    echo "   1. Add repository topics (sports-betting, parlay, nfl, python, etc.)"
    echo "   2. Update repository description if needed"
    echo "   3. Star your own repository ⭐"
    echo "   4. Enable Issues and Discussions"
    echo ""
    echo "📚 See GITHUB_UPLOAD_GUIDE.md for more post-upload steps"
    echo ""
else
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  ❌ PUSH FAILED"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
    echo "Common issues:"
    echo ""
    echo "1. Repository doesn't exist yet on GitHub"
    echo "   → Create it at: https://github.com/new"
    echo ""
    echo "2. Authentication failed"
    echo "   → Use a Personal Access Token as password"
    echo "   → Create at: https://github.com/settings/tokens"
    echo ""
    echo "3. Repository already exists with content"
    echo "   → Force push: git push -u origin main --force"
    echo "   → (⚠️  This will overwrite remote content)"
    echo ""
    echo "To retry manually:"
    echo "  git push -u origin main"
    echo ""
fi
