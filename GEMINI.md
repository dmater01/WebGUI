# Web Grab: AI Browser Agent

An agentic browser automation project that leverages **Playwright** and **Google Gemini 3.5 Flash** to perform web tasks based on natural language goals. The agent "sees" the browser through screenshots and decides on actions (click, type, wait) to achieve the specified objective.

## 🚀 Quick Start

### Prerequisites
- Python 3.13+
- [Playwright](https://playwright.dev/python/docs/intro)
- Gemini API Key (set as `GEMINI_API_KEY` environment variable)

### Installation
```powershell
pip install -r requirements.txt
playwright install chromium
```

### Usage
- **Add a new site:**
  ```powershell
  python agent_v2.py --add "SiteName" "https://example.com" "username"
  ```
- **Run the agent with a goal:**
  ```powershell
  python agent_v2.py --run "SiteName" "Find the latest report and summarize it"
  ```
- **List saved sites:**
  ```powershell
  python agent_v2.py --list
  ```

## 🛠 Project Structure

- `agent_v2.py`: The primary entry point. Implements the `agent_loop` which uses Gemini to analyze screenshots and execute Playwright actions.
- `browser_use_auth.py`: Utility for handling login flows and saving/loading browser storage states (cookies, local storage).
- `sites_config.json`: Configuration file storing site URLs, associated session paths, and usernames.
- `sessions/`: Directory where browser session states are stored to maintain persistence across runs.
- `requirements.txt`: Project dependencies (`google-genai`, `Pillow`, `playwright`).

## 🧠 Core Concepts

### Agentic Loop
The agent operates in a loop (`agent_loop` in `agent_v2.py`):
1. Captures a screenshot of the current page.
2. Sends the screenshot and the goal to Gemini 3.5 Flash.
3. Gemini returns a JSON object with the next action (click, type, wait, or success).
4. Playwright executes the action.
5. Repeat until the goal is reached or max steps are hit.

### Session Management
The project uses Playwright's `storage_state` to bypass repeated login steps. `browser_use_auth.py` can be used to manually or semi-automatically establish these sessions.

## 📝 Development Conventions

- **AI Integration**: Always use the modern `google-genai` SDK for Gemini interactions.
- **Error Handling**: The agent attempts to recover from failed actions by re-evaluating the screen in the next step.
- **Debugging**: Step-by-step screenshots (`step_N.png`) are saved in the root directory for auditing agent decisions.
