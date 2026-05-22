import cv2
import pytesseract
import openai

# Set up OpenAI API key
openai.api_key = 'YOUR_OPENAI_API_KEY'

# Path to the tesseract executable, modify based on your installation path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

def preprocess_and_extract_text(image_path):
    # Load the image
    img = cv2.imread(image_path)

    # Convert to grayscale
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

    # Reduce noise using Gaussian blur
    blurred = cv2.GaussianBlur(gray, (5,5), 0)

    # Apply Otsu's thresholding
    _, thresh = cv2.threshold(blurred, 0, 255, cv2.THRESH_BINARY_INV + cv2.THRESH_OTSU)

    # Dilation to bolden the text
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (3,3))
    dilated = cv2.dilate(thresh, kernel, iterations=1)

    # Extract text using pytesseract
    text = pytesseract.image_to_string(dilated)
    
    return text

def generate_report_with_openai(input_text):
    # Interact with OpenAI API
    response = openai.Completion.create(
        model="gpt-3.5-turbo",
        prompt=f"Generate a report based on the following data:\n{input_text}",
        max_tokens=500
    )
    
    return response.choices[0].text.strip()

# Use the functions
image_path = 'Web capture_18-10-2023_20050_10.61.0.10.jpeg' # Modify with your image path
extracted_text = preprocess_and_extract_text(image_path)

# Get the report from OpenAI
report = generate_report_with_openai(extracted_text)

# Output the report
print(report)
