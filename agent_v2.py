import asyncio
import os
import json
import sys
from playwright.async_api import async_playwright
from google import genai
from google.genai import types
from PIL import Image
from typing import Optional, List, Dict

# Setup Gemini API Key
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

SECURITY_SYSTEM_PROMPT = (
    "You are a Professional Browser Automation Expert. Your primary objective is to interact with web interfaces "
    "through screenshots and CSS selectors to accomplish specific user goals. You operate with extreme precision, "
    "security awareness, and efficiency.\n\n"
    "CRITICAL AUTOMATION MANDATE (STRICT TOKEN ENFORCEMENT):\n"
    "If you encounter a login screen or any credential field (username/password) and the 'Goal' does not contain credentials:\n"
    "- For the USERNAME field: You MUST set 'action' to 'type' and 'text' to 'USER_NAME_REQUIRED'.\n"
    "- For the PASSWORD field: You MUST set 'action' to 'type' and 'text' to 'USER_PASSWORD_REQUIRED'.\n"
    "Do NOT explain why you need it. Do NOT guess. Use these tokens EXACTLY.\n\n"
    "CORE SECURITY MANDATES:\n"
    "1. Credential Protection: NEVER extract, log, or display passwords, API keys, or session tokens.\n"
    "2. NO GUESSING: NEVER guess or use default values. ONLY use the tokens above.\n"
    "3. Negative Constraint: Do NOT include any usernames or passwords in your 'reason' field.\n"
    "4. Data Minimization: Only interact with and extract data directly required to achieve the user's Goal.\n"
    "5. Output Sanitization: Your 'reason' and 'SUCCESS' messages must be free of any credentials.\n\n"
    "OPERATIONAL GUIDELINES:\n"
    "- Visual Analysis: Identify buttons, input fields, and navigation menus carefully.\n"
    "- Action History: Do NOT repeat the same failed action indefinitely.\n"
    "- Action Logic: Decide between 'click', 'type', 'wait', or 'none'.\n\n"
    "RESPONSE FORMAT:\n"
    "You must respond ONLY with a valid JSON object. Do not include any text before or after the JSON."
)

# Configuration Files
CONFIG_FILE = "sites_config.json"
STORAGE_STATE_DIR = "sessions"

if not os.path.exists(STORAGE_STATE_DIR):
    os.makedirs(STORAGE_STATE_DIR)

def load_config() -> Dict:
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, "r") as f:
            return json.load(f)
    return {"sites": {}}

def save_config(config: Dict):
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f, indent=4)

async def get_selectors_with_ai(page, screenshot_path):
    """Uses Gemini to discover login selectors."""
    img = Image.open(screenshot_path)
    prompt = (
        "Analyze this login page. Identify CSS selectors for username, password, and login button. "
        "Return ONLY a JSON object: {\"username\": \"...\", \"password\": \"...\", \"button\": \"...\"}"        
    )
    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=[prompt, img],
        config=types.GenerateContentConfig(
            system_instruction=SECURITY_SYSTEM_PROMPT,
            response_mime_type="application/json"
        )
    )
    return json.loads(response.text)

async def agent_loop(page, goal: str, max_steps: int = 10, username: Optional[str] = None, password: Optional[str] = None):
    """The 'Agentic' part: AI looks at the screen and decides what to do next."""
    history = []
    browser_logs = []
    network_errors = []

    # Attach listeners
    page.on("console", lambda msg: browser_logs.append(f"[{msg.type}] {msg.text}"))
    page.on("requestfailed", lambda req: network_errors.append(f"FAILED: {req.url} ({req.failure.error_text if req.failure else 'Unknown error'})"))
    page.on("response", lambda res: network_errors.append(f"HTTP {res.status}: {res.url}") if res.status >= 400 else None)

    last_action_error = None

    for step in range(max_steps):
        print(f"\n--- Agent Step {step + 1}/{max_steps} ---", flush=True)
        screenshot_path = f"step_{step}.png"

        try:
            print(f"[DEBUG] Capturing screenshot: {screenshot_path}", flush=True)
            # Ensure page is stable before screenshot
            await page.wait_for_load_state("load", timeout=5000)
            await page.screenshot(path=screenshot_path, timeout=5000)
            img = Image.open(screenshot_path)
        except Exception as e:
            print(f"[DEBUG] Screenshot failed: {e}. Retrying after wait...", flush=True)
            await asyncio.sleep(2)
            continue

        history_str = "\n".join(history[-3:])

        # Collect recent technical context
        tech_context = ""
        if browser_logs:
            tech_context += "\nRecent Console Logs:\n" + "\n".join(browser_logs[-5:])
        if network_errors:
            tech_context += "\nRecent Network Errors:\n" + "\n".join(network_errors[-5:])

        error_context = f"\nIMPORTANT - PREVIOUS ACTION FAILED: {last_action_error}" if last_action_error else ""

        prompt = (
            f"Goal: {goal}\n"
            f"Previous Actions:\n{history_str if history_str else 'None'}\n"
            f"{tech_context}\n"
            f"{error_context}\n"
            "Look at this screenshot and technical logs. Your task is to reach the goal.\n"
            "If the last action failed, try a different selector or approach (e.g., using Tab keys or clicking a parent element).\n"
            "IMPORTANT: If a login is required, use 'USER_NAME_REQUIRED' and 'USER_PASSWORD_REQUIRED' as the ONLY text for credential fields.\n"
            "If the goal is achieved, start your response with 'SUCCESS: ' followed by the result.\n"
            "Return ONLY a JSON object: {\"action\": \"click|type|wait|none\", \"selector\": \"...\", \"text\": \"...\", \"reason\": \"...\"}"
        )

        print("[DEBUG] Sending to Gemini for decision...", flush=True)
        try:
            response = client.models.generate_content(
                model='gemini-3.5-flash',
                contents=[prompt, img],
                config=types.GenerateContentConfig(
                    system_instruction=SECURITY_SYSTEM_PROMPT,
                    response_mime_type="application/json"
                )
            )
            decision = json.loads(response.text)
        except Exception as e:
            print(f"[DEBUG] AI Interaction failed: {e}", flush=True)
            continue

        print(f"AI Decision: {decision.get('reason', 'No reason provided')}", flush=True)
        history.append(f"Step {step+1}: {decision.get('reason', 'No reason')}")
        last_action_error = None # Reset on new decision

        if "SUCCESS" in decision.get('reason', '') or decision['action'] == "none":
            print(f"Goal Reached or Agent Stopped.", flush=True)
            if "SUCCESS" in decision.get('reason', ''):
                print(f"RESULT: {decision['reason']}", flush=True)
            break

        try:
            if decision['action'] == "click":
                print(f"[DEBUG] Clicking: {decision['selector']}", flush=True)
                await page.click(decision['selector'], timeout=10000)
            elif decision['action'] == "type":
                text_to_type = decision['text']

                if text_to_type == "USER_NAME_REQUIRED":
                    text_to_type = username if username else "NO_USER"
                elif text_to_type == "USER_PASSWORD_REQUIRED":
                    text_to_type = password if password else "NO_PW"

                print(f"[DEBUG] Typing into: {decision['selector']}", flush=True)
                # Ensure element is ready and visible
                await page.wait_for_selector(decision['selector'], state="visible", timeout=5000)
                await page.click(decision['selector'], timeout=5000)
                await page.fill(decision['selector'], "")
                await page.type(decision['selector'], text_to_type, delay=30)
                await page.keyboard.press("Tab")
                await asyncio.sleep(1)

            elif decision['action'] == "wait":
                print("[DEBUG] Waiting...", flush=True)
                await asyncio.sleep(2)

            await page.wait_for_load_state("networkidle", timeout=10000)
        except Exception as e:
            error_type = type(e).__name__
            last_action_error = f"[{error_type}] {str(e)}"
            print(f"[DEBUG] Action failed: {last_action_error}. Informing AI in next step...", flush=True)
import argparse

async def main():
    parser = argparse.ArgumentParser(description="AI Browser Agent")
    parser.add_argument("--add", nargs=3, metavar=('NAME', 'URL', 'USER'), help="Add a new site: name url username")
    parser.add_argument("--run", nargs=2, metavar=('NAME', 'GOAL'), help="Run agent on a saved site: name goal")
    parser.add_argument("--list", action="store_true", help="List saved sites")
    args = parser.parse_args()

    config = load_config()
    
    if args.list:
        print("\nSaved Sites:")
        for name, data in config.get("sites", {}).items():
            user_info = f" (User: {data['username']})" if 'username' in data else ""
            print(f"- {name}: {data['url']}{user_info}")
        return

    if args.add:
        name, url, user = args.add
        import getpass
        pw = getpass.getpass(f"Password for {user}: ")

        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context(ignore_https_errors=True)
            page = await context.new_page()
            await page.goto(url)
            await page.wait_for_load_state("networkidle")

            await page.screenshot(path="temp_discovery.png")
            selectors = await get_selectors_with_ai(page, "temp_discovery.png")

            await page.fill(selectors['username'], user)
            await page.fill(selectors['password'], pw)
            await page.click(selectors['button'])
            await page.wait_for_load_state("networkidle")

            session_path = os.path.join(STORAGE_STATE_DIR, f"{name}.json")
            await context.storage_state(path=session_path)

            config["sites"][name] = {"url": url, "session": session_path, "username": user, "password": pw}
            save_config(config)
            print(f"Site '{name}' saved successfully!")
            await browser.close()
            return

    if args.run:
        site_name, goal = args.run
        if site_name not in config["sites"]:
            print(f"Error: Site '{site_name}' not found.")
            return
        
        site_data = config["sites"][site_name]
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            # Use separate session file for run context
            context = await browser.new_context(ignore_https_errors=True)
            if os.path.exists(site_data["session"]):
                await context.add_cookies(json.load(open(site_data["session"]))['cookies'])

            page = await context.new_page()
            print(f"[DEBUG] Navigating to: {site_data['url']}", flush=True)
            try:
                await page.goto(site_data["url"], timeout=30000)
            except Exception as e:
                print(f"[DEBUG] Initial navigation timed out: {e}. Attempting to proceed...", flush=True)
            
            await agent_loop(page, goal, username=site_data.get("username"), password=site_data.get("password"))
            await browser.close()
        return

    # Interactive menu logic...
    print("Please use --run or --add flags for automation.")

if __name__ == "__main__":
    asyncio.run(main())
