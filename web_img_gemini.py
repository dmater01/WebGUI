from google import genai
from google.genai import types
import PIL.Image
import os
from typing import Optional

# Setup Gemini API Key
api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    # Fallback for demonstration; in production, use environment variables
    api_key = "YOUR_GEMINI_API_KEY"

# New Client-based architecture (google-genai)
client = genai.Client(api_key=api_key)

def generate_report_from_image(image_path: str, prompt: Optional[str] = None) -> str:
    """
    Uses Gemini 3.5 Flash via the modern google-genai SDK to analyze an image.
    """
    if not prompt:
        prompt = "Analyze this image and generate a professional, structured report. Include key data points and a summary."

    # Load the image
    img = PIL.Image.open(image_path)

    # Generate content using the new models.generate_content method
    response = client.models.generate_content(
        model='gemini-3.5-flash',
        contents=[prompt, img]
    )
    
    return response.text

if __name__ == "__main__":
    # Path to your image
    image_path = 'Web capture_18-10-2023_20050_10.61.0.10.jpeg'
    
    if os.path.exists(image_path):
        print(f"Analyzing {image_path} with Gemini 3.5 Flash (Modern SDK)...")
        try:
            report = generate_report_from_image(image_path)
            print("\n--- GENERATED REPORT ---")
            print(report)
        except Exception as e:
            print(f"Error generating report: {e}")
            if "API_KEY_INVALID" in str(e):
                print("Tip: Please set your GEMINI_API_KEY environment variable.")
    else:
        print(f"Error: Image not found at {image_path}")
