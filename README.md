# CODEX BD AI

CLI AI coding and automation agent for Android Termux featuring a full-screen fresh launch screen, ASCII AI emblem, **CODEX BD AI** banner, git-branch shell prompt, and interactive Termux API key setup.

**Brand:** CodexBD  
**Developer:** Khokon Talukdar

---

## Where to Run Each Command

```text
+-------------------------------------------------------------------+
| WHERE TO RUN COMMANDS                                             |
+-------------------------------------------------------------------+
| 1. Termux Shell (~ $)        -> Install packages, clone repo,     |
|                                 export env vars, push to GitHub.  |
|                                                                   |
| 2. Inside CODEX BD AI (╰─❯)  -> Run /key, /model, /setup, /clear, |
|                                 exit, or type coding/file tasks.  |
+-------------------------------------------------------------------+
```

---

## Your API Key Box

```text
+-------------------------------------------------------------------+
|                           YOUR API KEY                            |
+-------------------------------------------------------------------+
| Replace YOUR_API_KEY with your own Grok API key in Termux:        |
|                                                                   |
|   YOUR_API_KEY                                                    |
+-------------------------------------------------------------------+
```

---

## Base URL Box (Copy Directly)

```text
https://api.groq.com/openai/v1/chat/completions
```

---

## Default Model Box (Copy Directly)

```text
openai/gpt-oss-120b
```

---

## 1. Install Python & Git in Termux

**Where to run:** `Termux Shell (~ $)`

```bash
pkg update -y && pkg upgrade -y
pkg install -y python git
```

---

## 2. Clone & Open CodexBD-AI Folder

**Where to run:** `Termux Shell (~ $)`

```bash
cd ~
git clone https://github.com/codex1971/CodexBD-AI.git
cd CodexBD-AI
```

---

## 3. Install Python Requirements

**Where to run:** `Termux Shell (~ $)` (inside `CodexBD-AI` folder)

```bash
pip install -r requirements.txt
```

---

## 4. Start CODEX BD AI

**Where to run:** `Termux Shell (~ $)` (inside `CodexBD-AI` folder)

```bash
python agent.py
```

---

## 5. Set Your API Key & Complete Setup (What to Do After Entering Key)

### Step 5A: Enter API Key, Confirm Base URL & Model
**Where to run:** `Termux Shell (~ $)` (runs automatically on first launch or when you run `/setup`)

```bash
python agent.py
```

When the setup prompts appear in Termux:
1. **API Key:** paste `YOUR_API_KEY` (your own Grok API key) and press **Enter**.
2. **Base URL:** press **Enter** to keep the default URL, or copy and paste the Base URL from the box above:

```text
https://api.groq.com/openai/v1/chat/completions
```

3. **Model:** press **Enter** to keep the default model, or copy and paste the model from the box above:

```text
openai/gpt-oss-120b
```

After pressing **Enter** on **Model**, setup finishes and opens the **CODEX BD AI** screen with the `╰─❯` prompt.

### Step 5B: Set or Update API Key Anytime Inside the Agent
**Where to run:** `Inside CODEX BD AI (╰─❯)`

```text
/key YOUR_API_KEY
```

### Step 5C: Save API Key & Base URL in ~/.bashrc
**Where to run:** `Termux Shell (~ $)`

```bash
echo 'export AGENT_BASE_URL="https://api.groq.com/openai/v1/chat/completions" AGENT_MODEL="openai/gpt-oss-120b" AGENT_API_KEY="YOUR_API_KEY"' >> ~/.bashrc && source ~/.bashrc
```

---

## 6. Commands & Prompts After API Key Setup (Inside Agent)

**Where to run:** `Inside CODEX BD AI (╰─❯)`

```text
/setup
```

```text
/model openai/gpt-oss-120b
```

```text
/clear
```

```text
exit
```

Example task prompt to test right after setup (`Inside CODEX BD AI (╰─❯)`):

```text
List all files in the current directory
```

---

## 7. Push Project to GitHub

**Where to run:** `Termux Shell (~ $)` (inside `CodexBD-AI` folder)

```bash
git init
git branch -M main
git add agent.py requirements.txt .gitignore README.md LICENSE
git commit -m "feat: release CODEX BD AI CLI agent"
git remote add origin https://github.com/codex1971/CodexBD-AI.git
git push -u origin main
```

---

## License

This project is licensed under the **MIT License**. See the [LICENSE](LICENSE) file for details.
