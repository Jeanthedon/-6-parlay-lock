# GitHub Upload Guide

## Quick Start (Command Line)

### 1. Initialize Git Repository
```bash
cd "/Volumes/Million Plug/6 parlay lock "

# Initialize git
git init

# Add all files
git add .

# Make first commit
git commit -m "Initial commit: 6 Parlay Lock System with NFL Props Pressure Testing Framework"
```

### 2. Create GitHub Repository
1. Go to https://github.com/new
2. Repository name: `6-parlay-lock` (or your preferred name)
3. Description: "Professional sports betting parlay system with zero overlap, bias detection, and comprehensive pressure testing"
4. Choose: **Public** or **Private**
5. **DO NOT** initialize with README (we already have one)
6. Click "Create repository"

### 3. Connect and Push
```bash
# Add your GitHub repository as remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/6-parlay-lock.git

# Push to GitHub
git branch -M main
git push -u origin main
```

## Alternative: GitHub Desktop (GUI)

### 1. Install GitHub Desktop
Download from: https://desktop.github.com/

### 2. Add Repository
1. Open GitHub Desktop
2. File → Add Local Repository
3. Choose: `/Volumes/Million Plug/6 parlay lock `
4. Click "create a repository here" if prompted

### 3. Publish to GitHub
1. Click "Publish repository" button (top right)
2. Enter repository name: `6-parlay-lock`
3. Add description (optional)
4. Choose Public/Private
5. Click "Publish Repository"

## What Will Be Uploaded

### Core System Files
- `optimized_6_parlay_system.py` - Main parlay generator
- `confidence_override_engine.py` - 6-layer evaluation system
- `bias_tracker.py` - Automatic bias detection
- `mandatory_checks_integration.py` - Data validation
- `parlay_builder.py` - EV-optimized parlay construction
- `bankroll_manager.py` - Bankroll tracking
- `talk_to_system.py` - Conversational interface
- And all other core Python files...

### Pressure Testing Framework (NEW!)
- `nfl_props_pressure_tester.py` - Main orchestrator
- `nfl_props_load_generator.py` - Load generation
- `pressure_test_monitor.py` - Performance tracking
- `pressure_test_config.json` - Configuration
- `run_pressure_test.sh` - Interactive runner
- `system_pressure_tester.py` - Smart prop validation
- `full_system_pressure_tester.py` - Chaos engineering

### Documentation
- `README.md` - Main guide
- `STATUS.txt` - Quick reference
- `NFL_PROPS_PRESSURE_TESTING.md` - Pressure testing guide
- `THE_PHILOSOPHY.txt` - Conviction betting principles
- All other documentation files...

### Configuration
- `requirements.txt` - Python dependencies
- `.gitignore` - Files to exclude
- `pressure_test_config.json` - Test configuration

### Data Files (Included)
- `data/nfl_props.csv` - Sample NFL props
- `data/override/` - Configuration files
- `deployment_results/sample_input.csv` - Sample data

**Note**: Output files (CSVs, JSONs) in `deployment_results/` are included by default. If you want to exclude them, uncomment the relevant lines in `.gitignore`.

## Files Excluded (via .gitignore)
- Python cache files (`__pycache__/`, `*.pyc`)
- Virtual environments (`venv/`, `env/`)
- IDE settings (`.vscode/`, `.idea/`)
- Environment variables (`.env`)
- Temporary test files
- API keys and secrets

## Repository Settings (Recommended)

### Topics/Tags (for discoverability)
Add these topics in GitHub repository settings:
- `sports-betting`
- `parlay`
- `nfl`
- `mlb`
- `python`
- `pandas`
- `load-testing`
- `pressure-testing`
- `zero-overlap`
- `conviction-betting`

### Branch Protection (Optional)
If working with a team:
1. Settings → Branches → Add rule
2. Branch name pattern: `main`
3. Enable:
   - Require pull request reviews
   - Require status checks to pass

### GitHub Actions (Future - CI/CD)
Create `.github/workflows/tests.yml`:
```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - uses: actions/setup-python@v4
        with:
          python-version: '3.8'
      - run: pip install -r requirements.txt
      - run: python3 full_system_pressure_tester.py
```

## After Upload

### 1. Verify Files
Visit your repository: `https://github.com/YOUR_USERNAME/6-parlay-lock`
- Check all files uploaded correctly
- Review README.md renders properly
- Test clone: `git clone https://github.com/YOUR_USERNAME/6-parlay-lock.git`

### 2. Update Repository Description
1. Click ⚙️ (Settings) on repository page
2. Add description: "Professional sports betting parlay system with zero overlap, bias detection, and NFL props pressure testing framework"
3. Add website (if you have one)
4. Add topics (see list above)

### 3. Create Releases (Optional)
1. Click "Releases" → "Create a new release"
2. Tag: `v1.0.0`
3. Title: "Initial Release - 6 Parlay Lock System"
4. Description:
   ```
   Initial release of the 6 Parlay Lock System with NFL Props Pressure Testing Framework.
   
   Features:
   - Zero overlap parlay generation
   - Automatic bias detection (55%/45% OVER/UNDER split)
   - 6-layer confidence override engine
   - Market diversity enforcement
   - Smart prop validation layer (8-layer trap detection)
   - NFL props pressure testing framework (10-25k RPS)
   - Full system chaos testing
   - Conversational interface
   
   See README.md for complete documentation.
   ```
5. Publish release

## Collaboration Setup

### For Contributors
```bash
# Fork the repository on GitHub, then:
git clone https://github.com/YOUR_USERNAME/6-parlay-lock.git
cd 6-parlay-lock

# Create feature branch
git checkout -b feature/your-feature-name

# Make changes, then:
git add .
git commit -m "Description of changes"
git push origin feature/your-feature-name

# Create Pull Request on GitHub
```

### Code of Conduct (Optional)
Create `CODE_OF_CONDUCT.md`:
```markdown
# Code of Conduct

## Our Pledge
This project is focused on building a professional, transparent sports betting system.

## Standards
- Be respectful of different viewpoints
- Provide constructive feedback
- Focus on what is best for the community

## Enforcement
Violations should be reported to [your email]
```

### Contributing Guide (Optional)
Create `CONTRIBUTING.md`:
```markdown
# Contributing to 6 Parlay Lock System

## How to Contribute
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Testing
Before submitting:
- Run `python3 system_health_check.py`
- Run `python3 full_system_pressure_tester.py`
- Test your changes with sample data

## Code Style
- Follow PEP 8 guidelines
- Add docstrings to functions
- Comment complex logic
```

## Troubleshooting

### Large File Error
If you get "file too large" error:
```bash
# Check file sizes
find . -type f -size +50M

# If deployment_results/ files are large, exclude them:
# Edit .gitignore, uncomment the deployment_results/ lines
```

### Authentication Issues
```bash
# Use Personal Access Token instead of password
# GitHub Settings → Developer settings → Personal access tokens → Generate new token
# Use token as password when prompted
```

### Already Initialized Git
```bash
# If you see "already exists" error:
rm -rf .git
git init
# Then follow steps above
```

## Security Notes

### Before Upload - VERIFY:
1. **No API Keys**: Check all files for hardcoded keys
2. **No Personal Data**: Remove any personal betting records
3. **No Credentials**: Verify no passwords in config files
4. **Check .env Files**: These should be in `.gitignore`

### Sensitive Files Check:
```bash
# Search for potential secrets:
grep -r "api_key" .
grep -r "password" .
grep -r "secret" .
grep -r "token" .
```

## Next Steps After Upload

1. **Add GitHub Star** - Star your own repo
2. **Share Link** - Share with collaborators
3. **Enable Issues** - For bug reports and features
4. **Enable Discussions** - For community Q&A
5. **Add License** - Choose MIT, Apache, or GPL
6. **Create Wiki** - For extended documentation
7. **Set Up CI/CD** - GitHub Actions for automated testing

## Repository URL
After creation, your repo will be at:
```
https://github.com/YOUR_USERNAME/6-parlay-lock
```

Clone URL:
```
git clone https://github.com/YOUR_USERNAME/6-parlay-lock.git
```

---

**Need Help?** Check GitHub's documentation:
- https://docs.github.com/en/get-started/importing-your-projects-to-github/importing-source-code-to-github/adding-locally-hosted-code-to-github
