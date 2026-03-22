# 🚀 GITHUB SETUP - JUST COPY PASTE!

## STEP 1: GitHub Account & Repo Banao

1. Go to: https://github.com/signup
2. Account banao
3. Go to: https://github.com/new
4. **Repository name:** smartplan
5. **Description:** AI Task Management App
6. ✅ **PRIVATE** select kar
7. Click **Create repository**

---

## STEP 2: Copy Your Info

After repo creates, you will see:

```
https://github.com/YOUR-USERNAME/smartplan.git
```

**YOUR-USERNAME** = Your GitHub username

Example: `https://github.com/krishnasingh/smartplan.git`

---

## STEP 3: Open Terminal

**Option A (Best):** VS Code mein
- Ctrl + ` (backtick)

**Option B:** Windows PowerShell
- Right-click folder → Open PowerShell here

---

## STEP 4: Copy-Paste These Commands ONE BY ONE

### Command 1:
```
git init
```
Press Enter

### Command 2:
```
git config user.name "Krishna Singh"
```
Press Enter

### Command 3:
```
git config user.email "your-email@gmail.com"
```
Press Enter (Replace email)

### Command 4:
```
git add .
```
Press Enter

### Command 5:
```
git commit -m "Initial commit - SmartPlan AI"
```
Press Enter

### Command 6 (IMPORTANT):
```
git branch -M main
```
Press Enter

### Command 7 (REPLACE):
```
git remote add origin https://github.com/YOUR-USERNAME/smartplan.git
```
Press Enter

**REPLACE:** YOUR-USERNAME with your GitHub username!

### Command 8:
```
git push -u origin main
```
Press Enter

It will ask for GitHub password - paste your GitHub **Personal Access Token** (not password!)

---

## Personal Access Token Banao (If Needed)

1. Go to: https://github.com/settings/tokens
2. Click **Generate new token**
3. Select: `repo` checkbox
4. Click **Generate token**
5. Copy the token
6. Paste it in terminal (when asked for password)

---

## ✅ DONE!

After push, your repo link:

```
https://github.com/YOUR-USERNAME/smartplan
```

Share this link with others! 🎉

---

## 🆘 If Error Comes:

### "git: The term not found"
→ Git not installed
→ Download: https://git-scm.com/download/win
→ Install & Restart terminal

### "fatal: not a git repository"
→ Make sure you're in correct folder:
```
cd "c:\Users\Krishna singh\Desktop\my work"
```

### "Permission denied"
→ Check your GitHub token (use token, not password)

---

**READY? Start Command 1!** 👇
