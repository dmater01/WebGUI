# AI Browser Agent: Technical Guide

This document provides a deep dive into the architecture, implementation details, and design patterns of the **Web Grab AI Browser Agent**.

---

## 1. System Architecture

The application is a Python-based autonomous agent that bridges the gap between **Computer Vision** (Gemini) and **Browser Automation** (Playwright).

### High-Level Component Diagram
1.  **Orchestrator (`agent_v2.py`)**: Manages the main execution loop, CLI arguments, and state.
2.  **Vision Engine (Gemini 3.5 Flash)**: Processes screenshots to identify UI elements and decide on strategic actions.
3.  **Automation Engine (Playwright)**: Executes the physical clicks, typing, and navigation commands.
4.  **State Layer (`sessions/`)**: Persists browser storage states (cookies/localStorage) to bypass authentication hurdles.

---

## 2. The Agentic Loop

The core logic resides in the `agent_loop` function. It operates on an iterative feedback loop:

1.  **Perception**: `page.screenshot()` captures the current DOM state as an image.
2.  **Cognition**: The image + Goal + `SECURITY_SYSTEM_PROMPT` are sent to Gemini.
3.  **Decision**: Gemini returns a JSON object containing:
    - `action`: The primitive to execute.
    - `selector`: The CSS selector to target.
    - `text`: Optional payload.
    - `reason`: The internal rationale.
4.  **Action**: Playwright attempts to perform the action. If it fails (e.g., timeout), the loop catches the exception and proceeds to the next iteration for re-evaluation.

---

## 3. AI Integration & Prompt Engineering

### System Instruction
We use the `system_instruction` parameter in the `google-genai` SDK. This is superior to standard user prompts because it anchors the model's behavior at a system level, making it harder to bypass via prompt injection.

### Response Schema
To ensure reliable parsing, we force Gemini to respond in JSON mode using:
`config=types.GenerateContentConfig(response_mime_type="application/json")`

---

## 4. Authentication & Session Management

### Smart Login Discovery
The `get_selectors_with_ai` function uses a specialized vision prompt to identify login fields. This removes the need for hardcoded selectors, making the agent compatible with any login page out of the box.

### Persistence
Once logged in, the agent calls `context.storage_state(path=session_path)`. This saves:
- Cookies
- Local Storage
- Session Storage

On subsequent runs, the browser context is initialized with this file, allowing the agent to start deep inside a web application without re-authenticating.

---

## 5. Security Architecture

### The "No-Placeholder" Mandate
The code and prompt are engineered to never speculate on credentials. 
- **Code Level**: `getpass.getpass()` ensures passwords never echo in the terminal.
- **Prompt Level**: The `SECURITY_SYSTEM_PROMPT` forbids the AI from using default values like `admin` or `root` unless they match the user-provided authorized data.

### Destructive Action Guardrails
The agent uses **Semantic Intent Validation**. If a goal is ambiguous, the system prompt's instruction on "Destructive Action Prevention" forces the AI to `wait` or `none` rather than risk clicking a `Delete` button.

---

## 6. Development & Extensibility

### Dependencies
- `google-genai`: Uses the modern Vertex-compatible SDK for Gemini.
- `playwright`: Async version for non-blocking browser operations.
- `Pillow`: For image preprocessing before sending to the LLM.

### Future Improvements
- **Shadow DOM Support**: Improving selector discovery for modern frameworks (React/Vue).
- **Multi-Modal feedback**: Allowing the agent to read console logs for debugging.
- **Human-in-the-loop**: A mechanism to pause and ask the user for help when stuck.
