# Git Hub Upload Guide

## 📋 The Ultimate Remote Git Upload Guide
Always open your terminal inside your specific project folder (e.g., `C:\pyth\pv\Web_Grab`) before running these steps.

---

### Step 1: Initialize the Local Folder
If it is a brand new project, turn the folder into a local Git repository.
```powershell
git init
```

---

### Step 2: Configure Your `.gitignore`
Never upload your virtual environment files (`Lib/`, `env/`, `node_modules/`) or secret API keys. Create a `.gitignore` file to skip them automatically:
```powershell
# Create the file
type nul > .gitignore

# Append folders you want to ignore (e.g., the local Lib folder)
Add-Content .gitignore "Lib/`n"
Add-Content .gitignore ".env`n"
```

---

### Step 3: Save Your Files Locally
Package your files into a local branch commit.
```powershell
# Stage all files
git add .

# Save the files with a description message
git commit -m "Initial project snapshot"

# Ensure your local branch is named 'main'
git branch -M main
```

---

### Step 4: Link to Your GitHub Repository
Go to your browser, create an empty repository on GitHub, copy the URL, and link it:
```powershell
git remote add origin https://github.com
```
*(If you ever make a mistake or need to overwrite it, use `git remote set-url origin <URL>` instead).*

---

### Step 5: Remote Machine Login (The Device Code Fix)
Since standard browser popups fail on remote machines, use the GitHub CLI to authenticate with your phone or local computer browser:
```powershell
# 1. Run the login tool
& "C:\Program Files\GitHub CLI\gh.exe" auth login

# 2. Select: GitHub.com -> HTTPS -> Yes -> Login with a web browser
# 3. Copy the 8-digit code displayed in the terminal
# 4. Go to ://github.com on your phone/local laptop and enter it

# 5. Lock the credentials into Git
& "C:\Program Files\GitHub CLI\gh.exe" auth setup-git
```

---

### Step 6: Push Your Code Live
Send your local files to GitHub:
```powershell
git push -u origin main
```

---

### 🚨 Quick Troubleshooting Matrix

* **Error**: `src refspec main does not match any`
  * **Fix**: You forgot to run `git commit` first, or your local branch is named `master`. Run `git add .`, then `git commit -m "msg"`, then `git branch -M main`.
* **Error**: `remote: Permission to... denied to... (403)`
  * **Fix**: Windows is forcing a different, cached account profile. Run the Step 5 GitHub CLI commands to overwrite the local session.
* **Error**: `fatal: repository 'https://github.com' not found`
  * **Fix**: The remote origin URL got corrupted or is missing the repository path. Run `git remote set-url origin https://github.com`.
* **Problem**: Tracking your entire `C:\` drive
  * **Fix**: `git init` was accidentally run in the wrong parent folder. Run `Remove-Item -Path "C:\.git" -Recurse -Force` immediately to stop it.
