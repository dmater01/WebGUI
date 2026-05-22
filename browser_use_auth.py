import asyncio
import os
from playwright.async_api import async_playwright
from google import genai
from typing import Optional

# Setup Gemini API Key
api_key = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=api_key)

# Configuration
STORAGE_STATE = "auth_state.json"  # File to save/load login session

async def login_and_save_session(url, username_selector, password_selector, login_button_selector, username, password):
    """
    Automates the login process and saves the session (cookies/localStorage).
    """
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=False)  # Set to True for production
        context = await browser.new_context()
        page = await context.new_page()

        print(f"Navigating to {url} for login...")
        await page.goto(url)

        # Perform login
        await page.fill(username_selector, username)
        await page.fill(password_selector, password)
        await page.click(login_button_selector)

        # Wait for navigation or a specific element that appears after login
        await page.wait_for_load_state("networkidle")
        
        # Save storage state
        await context.storage_state(path=STORAGE_STATE)
        print(f"Login session saved to {STORAGE_STATE}")

        await browser.close()

async def browse_with_gemini(url, goal):
    """
    Uses a saved session to navigate and sends a screenshot to Gemini.
    """
    async with async_playwright() as p:
        # Load the saved session
        if not os.path.exists(STORAGE_STATE):
            print(f"Error: {STORAGE_STATE} not found. Please run login_and_save_session first.")
            return

        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(storage_state=STORAGE_STATE)
        page = await context.new_page()

        print(f"Navigating to {url} with saved session...")
        await page.goto(url)
        await page.wait_for_load_state("networkidle")

        # Take a screenshot
        screenshot_path = "browser_view.png"
        await page.screenshot(path=screenshot_path)
        print(f"Screenshot captured: {screenshot_path}")

        # Analyze with Gemini
        print("Sending to Gemini 3.5 Flash for analysis...")
        with open(screenshot_path, "rb") as f:
            from PIL import Image
            img = Image.open(screenshot_path)
            
            response = client.models.generate_content(
                model='gemini-3.5-flash',
                contents=[f"Goal: {goal}\nAnalyze this screen and tell me if I am logged in and what data is visible.", img]
            )
            
        print("\n--- GEMINI ANALYSIS ---")
        print(response.text)

        await browser.close()

import json

async def main():
    print("--- Generic AI Browser Assistant ---")
    
    # Configuration
    target_url = input("Enter target URL (e.g., https://mysite.com): ")
    
    print("\n1. Smart Login (AI Discovers Selectors)")
    print("2. Manual Login (You Provide Selectors)")
    print("3. Browse and Analyze (Reusing Session)")
    choice = input("Select an option (1/2/3): ")

    if choice == "1":
        user = input("Username: ")
        pw = input("Password: ")
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context(ignore_https_errors=True)
            page = await context.new_page()

            print(f"Navigating to {target_url} for Smart Discovery...")
            await page.goto(target_url)
            await page.wait_for_load_state("networkidle")

            # 1. Take screenshot of login page
            screenshot_path = "discovery_view.png"
            await page.screenshot(path=screenshot_path)
            
            from PIL import Image
            img = Image.open(screenshot_path)

            print("Gemini is identifying login elements...")
            # 2. Ask Gemini for selectors
            prompt = (
                "Analyze this login page. Identify the CSS selectors for the username/email field, "
                "the password field, and the login button. "
                "Return ONLY a JSON object with keys 'username', 'password', 'button'. "
                "Example: {\"username\": \"#email\", \"password\": \"input[name='pw']\", \"button\": \"button.submit\"}"
            )
            
            response = client.models.generate_content(
                model='gemini-3.5-flash',
                contents=[prompt, img],
                config=types.GenerateContentConfig(response_mime_type="application/json")
            )
            
            try:
                selectors = json.loads(response.text)
                print(f"Discovered: {selectors}")
                
                # 3. Perform login with discovered selectors
                print("Attempting automated login...")
                await page.fill(selectors['username'], user)
                await page.fill(selectors['password'], pw)
                await page.click(selectors['button'])
                
                await page.wait_for_load_state("networkidle")
                await context.storage_state(path=STORAGE_STATE)
                print(f"Success! Session saved to {STORAGE_STATE}")
            except Exception as e:
                print(f"Smart Login failed: {e}")
                print(f"Gemini's raw output was: {response.text}")
            finally:
                await browser.close()

    elif choice == "2":
        # Manual Login (Same as previous Choice 1)
        print("\nIdentify the login fields manually...")
        user_sel = input("Username selector: ")
        pass_sel = input("Password selector: ")
        btn_sel = input("Login button selector: ")
        user = input("Username: ")
        pw = input("Password: ") 
        
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context(ignore_https_errors=True)
            page = await context.new_page()
            await page.goto(target_url)
            try:
                await page.fill(user_sel, user)
                await page.fill(pass_sel, pw)
                await page.click(btn_sel)
                await page.wait_for_load_state("networkidle")
                await context.storage_state(path=STORAGE_STATE)
                print(f"Success! Session saved to {STORAGE_STATE}")
            except Exception as e:
                print(f"Login failed: {e}")
            finally:
                await browser.close()

    elif choice == "3":
        # Browse and Analyze (Same as previous Choice 2)
        goal = input("What do you want Gemini to find or analyze? ")
        async with async_playwright() as p:
            if not os.path.exists(STORAGE_STATE):
                print(f"No saved session found. Starting fresh...")
                context_args = {"ignore_https_errors": True}
            else:
                context_args = {"storage_state": STORAGE_STATE, "ignore_https_errors": True}

            browser = await p.chromium.launch(headless=True)
            context = await browser.new_context(**context_args)
            page = await context.new_page()
            await page.goto(target_url)
            await page.wait_for_load_state("networkidle")

            screenshot_path = "browser_view.png"
            await page.screenshot(path=screenshot_path, full_page=True)
            from PIL import Image
            img = Image.open(screenshot_path)
            
            print("Sending to Gemini 3.5 Flash...")
            response = client.models.generate_content(
                model='gemini-3.5-flash',
                contents=[
                    f"Goal: {goal}\n"
                    "Analyze this screenshot. "
                    "1. Identify state. 2. Extract data. 3. Suggest next step.", 
                    img
                ]
            )
            print("\n--- GEMINI ANALYSIS ---")
            print(response.text)
            await browser.close()

if __name__ == "__main__":
    asyncio.run(main())
