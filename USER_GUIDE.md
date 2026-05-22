# AI Browser Agent: User Guide

Welcome to the **Web Grab AI Browser Agent**! This tool leverages the power of Google Gemini 3.5 Flash and Playwright to automate web-based tasks using natural language goals. Instead of writing complex scripts, you simply tell the agent what you want to achieve, and it "sees" the browser to make it happen.

---

## 🛠 Prerequisites

Before you begin, ensure you have the following:
- **Python 3.13+** installed on your system.
- A **Google Gemini API Key**.
- **Playwright** dependencies installed.

---

## 🚀 Getting Started

### 1. Installation
Clone the repository or navigate to the project folder and run:
```powershell
# Install dependencies
pip install -r requirements.txt

# Install the Chromium browser engine
playwright install chromium
```

### 2. Setup Your API Key
Set your Gemini API key as an environment variable:
```powershell
# Windows (PowerShell)
$env:GEMINI_API_KEY = "your_api_key_here"

# Linux/macOS
export GEMINI_API_KEY="your_api_key_here"
```

---

## 🖥 How to Use

The agent can be used in two ways: **Interactive Menu** or **Direct CLI Commands**.

### A. The Interactive Menu (Recommended for Beginners)
Simply run the script without arguments to open the main menu:
```powershell
python agent_v2.py
```
From here, you can:
1. **Add/Login to a New Site**: Follow the prompts to save a site URL and login credentials. The AI will automatically discover the login fields for you.
2. **Run Agent on Saved Site**: Choose a saved site and give the agent a goal (e.g., "Find the latest system log and tell me the last error").
3. **List Saved Sites**: View all configured sites and their usernames.
4. **Exit**: Close the application.

### B. Command-Line Interface (For Advanced Users)
You can bypass the menu using specific flags:

*   **List all sites**:
    ```powershell
    python agent_v2.py --list
    ```
*   **Add a new site**:
    ```powershell
    python agent_v2.py --add "SiteName" "https://url.com" "username"
    ```
*   **Run a goal**:
    ```powershell
    python agent_v2.py --run "SiteName" "Your goal description here"
    ```

---

## 🧠 Core Concepts

### 1. Goals
A "Goal" is what you want the agent to do. Be specific!
*   *Bad Goal:* "Click things."
*   *Good Goal:* "Navigate to the Storage tab, find the 'Volumes' table, and tell me the capacity of the 'Data' volume."

### 2. Sessions
When you add a site, the agent saves your login session (cookies and local storage) in the `sessions/` folder. This means you don't have to log in every time you run a goal.

### 3. Agent Steps
The agent works in steps. It takes a screenshot, thinks, and acts. If you see it "Wait," it's likely letting the page load.

---

## 🛡 Security & Safety

Your safety is a priority. The agent is hard-coded with a **Security Mandate**:
- **Privacy**: It will never show or log your passwords.
- **Speculation**: It will not try to "guess" passwords or try unauthorized accounts.
- **Destructive Actions**: It will not click "Delete" or "Clear" buttons unless you explicitly tell it to (e.g., "I am sure, please click the Delete button").
- **Monitoring**: You can watch the agent work in real-time as the browser window opens.

---

## ❓ Troubleshooting

*   **ImportError: No module named 'google'**: Ensure you have run `pip install -r requirements.txt`.
*   **Action Failed... Trying to recover**: This is normal! The AI is smart and will try a different button or selector in the next step.
*   **Goal not reached**: If the agent stops before finishing, try giving it a more detailed, step-by-step goal.
*   **SSL Errors**: The agent is configured to ignore HTTPS errors for local/internal sites (like OneFS), but ensure your URL is correct.

---

## 📁 Project Structure

- `agent_v2.py`: The main application.
- `sites_config.json`: Where your site settings are stored.
- `sessions/`: Where your encrypted login states are kept.
- `step_N.png`: Screenshots of the agent's last run (useful for debugging).
