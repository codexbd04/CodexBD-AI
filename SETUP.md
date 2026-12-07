# CODEX BD AI — Setup & Usage Guide (Grok API Key)

**Project:** CodexBD-AI  
**Brand:** CodexBD  
**Developer:** Khokon Talukdar  
**Environment:** Android Termux (CLI AI Coding & Automation Agent)

This guide explains step by step how to install **CODEX BD AI** in Termux, obtain and configure your **Grok API Key** (`gsk_...`), use built-in commands, publish the repository to GitHub, and fix common errors.

---

## Table of Contents

1. [System Requirements](#1-system-requirements)
2. [Step-by-Step Installation in Termux](#2-step-by-step-installation-in-termux)
3. [How to Get Your Grok API Key](#3-how-to-get-your-grok-api-key)
4. [How to Set & Save Your Grok API Key (3 Methods)](#4-how-to-set--save-your-grok-api-key-3-methods)
5. [Built-in Agent Commands](#5-built-in-agent-commands)
6. [What You Can Do With CODEX BD AI](#6-what-you-can-do-with-codex-bd-ai)
7. [Publishing to GitHub (Step-by-Step)](#7-publishing-to-github-step-by-step)
8. [Troubleshooting Common Errors](#8-troubleshooting-common-errors)
9. [Security Best Practices](#9-security-best-practices)

---

## 1. System Requirements

Before starting, ensure you have:

* **Android Device** with **Termux** installed.
* **Stable Internet Connection** for package installation, GitHub operations, and Grok API requests.
* **Valid Grok API Key** (`gsk_...`) ready to paste into Termux.
* **Free Storage Space** for Python dependencies (`requests`, `rich`) and local config files.

---

## 2. Step-by-Step Installation in Termux

Open **Termux** and run these commands in order:

### Step 2.1: Update Termux and Install Python & Git
```bash
pkg update -y && pkg upgrade -y
pkg install -y python git
```
* **Verification:** Run `python --version` and `git --version` to verify both are installed properly.

### Step 2.2: Clone or Open the Repository Folder
If cloning from GitHub:
```bash
cd ~
git clone [https://github.com/codex1971/CodexBD-AI.git](https://github.com/codex1971/CodexBD-AI.git)
cd CodexBD-AI
```
If setting up locally in Termux:
```bash
mkdir -p ~/CodexBD-AI && cd ~/CodexBD-AI
```
* **Verification:** Run `ls -la` and confirm `agent.py` is present in the folder.

### Step 2.3: Install Required Python Packages
```bash
pip install --upgrade pip
pip install -r requirements.txt
```
Or install directly:
```bash
pip install requests rich
```
* **Verification:** Run `python -c "import requests, rich; print('READY')"` and confirm `READY` prints cleanly.

---

## 3. How to Get Your Grok API Key

1. Open your browser and visit **Groq Console** (`https://console.groq.com/`).
2. Sign in to your account.
3. Go to the **API Keys** section.
4. Click **Create API Key**, enter a label such as `codexbd-ai`, and **copy** your key (starts with `gsk_`).
5. Keep your Grok API key private and paste it only into Termux when configuring the agent.

---

## 4. How to Set & Save Your Grok API Key (3 Methods)

**CODEX BD AI** is configured to use your **Grok API Key** with:
* **Base URL:** `https://api.groq.com/openai/v1/chat/completions`
* **Default Model:** `openai/gpt-oss-120b`

Choose any of the three methods below to set your Grok API key:

### Method A: First-Time Setup Prompt Inside Termux (Recommended)
Run:
```bash
python agent.py
```
1. When prompted for **API Key**, paste your Grok API key (`gsk_...`).
2. Keep or confirm **Base URL** as `https://api.groq.com/openai/v1/chat/completions`.
3. Keep or confirm **Model** as `openai/gpt-oss-120b`.
4. Your Grok API key and settings are saved automatically in:
   ```text
   ~/.config/codexbd_ai/config.json
   ```
* **Verification:** Type `exit` and run `python agent.py` again—it should launch directly into the **CODEX BD AI** portal using your saved Grok API key.

### Method B: Set or Update Inside the Agent Using `/key`
Inside the agent prompt (`╰─❯`), type:
```text
/key gsk_your_actual_grok_api_key_here
```
* **Verification:** A confirmation message appears showing your Grok API key is saved in Termux.

### Method C: Export via `~/.bashrc` in Termux Shell
From the standard Termux shell prompt (`~ $`), run this single line with your real Grok API key:
```bash
echo 'export AGENT_BASE_URL="[https://api.groq.com/openai/v1/chat/completions](https://api.groq.com/openai/v1/chat/completions)" AGENT_MODEL="openai/gpt-oss-120b" AGENT_API_KEY="gsk_your_actual_grok_api_key_here"' >> ~/.bashrc && source ~/.bashrc
```
* **Verification:** Run `echo "$AGENT_API_KEY"` in Termux to verify the environment variable is set.

---

## 5. Built-in Agent Commands

While inside `python agent.py`, use these commands anytime:

| Command | Action |
| :--- | :--- |
| `/key <gsk_key>` | Save or update your Grok API key |
| `/model <model_name>` | Switch and save the active model |
| `/setup` | Open the interactive Grok API setup screen again |
| `/clear` | Clear saved session history and refresh the screen |
| `exit` | Exit **CODEX BD AI** back to Termux |

---

## 6. What You Can Do With CODEX BD AI

With your Grok API key active, you can ask the agent to help with:

* **Directory & File Inspection:** List files in a folder or read existing source files (`list_dir`, `read_file`).
* **Code Generation & Editing:** Create or update Python, HTML/CSS/JS, Bash, or config files with a syntax preview and approval prompt (`write_file`).
* **Shell Execution:** Run Termux shell commands, test scripts, check paths, or inspect git status after confirmation (`run_shell`).
* **Debugging & Refactoring:** Fix errors, clean up scripts, and organize project files.

---

## 7. Publishing to GitHub (Step-by-Step)

### Step 7.1: Check Your Files
Ensure your `CodexBD-AI` directory contains:
* `agent.py`
* `requirements.txt`
* `.gitignore`
* `README.md`
* `SETUP.md`

### Step 7.2: Create Repository `CodexBD-AI` on GitHub
1. Log in to GitHub (`https://github.com/`).
2. Create a new repository named **`CodexBD-AI`**.
3. Copy your repository clone URL (for example: `https://github.com/codex1971/CodexBD-AI.git`).

### Step 7.3: Push Code From Termux
```bash
cd ~/CodexBD-AI
git init
git branch -M main
git add agent.py requirements.txt .gitignore README.md SETUP.md
git commit -m "feat: add CodexBD-AI agent configured for Grok API key"
git remote add origin [https://github.com/codex1971/CodexBD-AI.git](https://github.com/codex1971/CodexBD-AI.git)
git push -u origin main
```
* **Verification:** Visit your GitHub repository page and confirm all files are pushed to the `main` branch.

---

## 8. Troubleshooting Common Errors

### Error: `401 Client Error: Unauthorized`
* **Cause:** Invalid, expired, missing, or placeholder API key.
* **Fix:** Run `/key gsk_your_real_key` or `/setup` inside the agent and verify your Grok API key is active.

### Error: `No connection adapters were found`
* **Cause:** Brackets, quotes, or extra characters in the Base URL string.
* **Fix:** Make sure the Base URL is cleanly set to `https://api.groq.com/openai/v1/chat/completions`.

### Error: `Missing dependencies. Install with: pip install requests rich`
* **Cause:** Required packages are not installed in Python.
* **Fix:** Run `pip install -r requirements.txt` or `pip install requests rich`.

### Git Push Authentication Issue
* **Cause:** GitHub credentials/token are not set up in Termux.
* **Fix:** Enter a valid GitHub Personal Access Token (PAT) when prompted or configure your Git credentials in Termux.

---

## 9. Security Best Practices

* **Never paste real Grok API keys** inside `agent.py`, `README.md`, `SETUP.md`, or Git commits.
* **Keep `~/.config/codexbd_ai/config.json` private** on your device.
* **Revoke and regenerate your Grok API key** immediately if it is ever exposed publicly.
* **Review file write and shell prompts** (`y`/`n`) carefully before confirming.
