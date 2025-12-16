# Sharing This Repository with Your Cofounder

This guide explains how to share this Instagram scraper project via Git (GitHub/GitLab).

## Quick Start

### 1. Create a GitHub/GitLab Repository

**Option A: GitHub**
1. Go to https://github.com/new
2. Create a new repository (e.g., `university-societies-scraper`)
3. **Don't** initialize with README (we already have one)
4. Copy the repository URL

**Option B: GitLab**
1. Go to https://gitlab.com/projects/new
2. Create a new project
3. Copy the repository URL

### 2. Push Your Code

```bash
# Add the remote repository
git remote add origin https://github.com/YOUR_USERNAME/university-societies-scraper.git
# (or your GitLab URL)

# Push to GitHub/GitLab
git branch -M main
git push -u origin main
```

### 3. Share with Your Cofounder

Send them:
- The repository URL
- Instructions to clone: `git clone https://github.com/YOUR_USERNAME/university-societies-scraper.git`

## What's Included

✅ **All source code** (scrapers, LLM extraction, Base44 integration)
✅ **Documentation** (README, setup guides, MMU setup guide)
✅ **Configuration templates** (.env.example)
✅ **Requirements** (requirements.txt)

❌ **NOT included** (safely excluded via .gitignore):
- `.env` file (contains API keys and credentials)
- `scraper.db` (database with events)
- Log files
- Temporary export files

## For Your Cofounder (MMU Setup)

Once they clone the repo, they should:

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up environment variables:**
   ```bash
   cp .env.example .env
   # Edit .env with their credentials
   ```

3. **Scrape MMU societies:**
   ```bash
   python3 scrape_mmu_societies.py
   ```
   This will create `mmu_societies_instagram.py` with all MMU society Instagram handles.

4. **Update config.py to use MMU societies:**
   ```python
   # In config.py, replace:
   from societies_instagram import SOCIETIES as SCRAPED_SOCIETIES
   
   # With:
   from mmu_societies_instagram import SOCIETIES as SCRAPED_SOCIETIES
   ```

5. **Run the Instagram scraper:**
   ```bash
   python3 main.py
   ```

## Security Notes

- ✅ API keys and credentials are in `.env` (excluded from Git)
- ✅ Each person uses their own `.env` file
- ✅ Database files are excluded (each person has their own)
- ⚠️ **Never commit `.env` files!**

## Collaboration Workflow

1. **Make changes** in your local copy
2. **Commit changes:**
   ```bash
   git add .
   git commit -m "Description of changes"
   git push
   ```
3. **Your cofounder pulls updates:**
   ```bash
   git pull
   ```

## Troubleshooting

**"Repository not found" error:**
- Make sure you've created the repository on GitHub/GitLab first
- Check the URL is correct

**"Permission denied" error:**
- Make sure you're authenticated (GitHub CLI or SSH keys)
- Or use HTTPS with personal access token

**Merge conflicts:**
- If both of you edit the same file, Git will ask you to resolve conflicts
- Usually safe to accept both changes or choose one version

