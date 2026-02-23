import openai
import json
from docx import Document
import os
from dotenv import load_dotenv

load_dotenv()  # Load environment variables

client = openai.OpenAI(api_key=os.getenv(" "))

# Function to extract text from .docx file
# Function to extract text from .docx file
def extract_text_from_docx(file_path):
    try:
        doc = Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs if para.text.strip()])
        return text
    except Exception as e:
        print(f"Error extracting text from docx: {e}")
        return ""

# Function to generate Q&A using OpenAI API
def generate_qa_from_text(text, num_qa=50):
    prompt = f"""
    Extract {num_qa} conversational question-answer pairs from the following text in an ordered manner.
    Ensure questions appear in three languages sequentially: Hindi, English, and Hinglish.
    Format each Q&A as JSON objects in JSON Lines format:

    Example Output:
    {{"question": "आईटी विभाग की जिम्मेदारी क्या है?", "answer": "आईटी विभाग नेटवर्क, सुरक्षा और यूजर सपोर्ट को मैनेज करता है।"}}
    {{"question": "What is the IT department responsible for?", "answer": "The IT department manages networking, security, and user support."}}
    {{"question": "IT department kya manage karta hai?", "answer": "IT department networking, security aur user support handle karta hai."}}

    Text:
    {text}
    """
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": "You are an AI that extracts ordered Q&A in Hindi, English, and Hinglish from text."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7
        )
        response_text = response.choices[0].message.content.strip()
        
        # Debugging: Print response to check format
        print("Raw API Response:", response_text)
        
        # Ensure valid JSON format
        response_text = response_text.replace("```json", "").replace("```", "").strip()
        
        # Check if response is a valid JSON list
        if response_text.startswith("[") and response_text.endswith("]"):
            return json.loads(response_text)
        else:
            print("Invalid JSON format received from API.")
            return []
    except json.JSONDecodeError as e:
        print(f"JSON Decode Error: {e}")
        return []
    except Exception as e:
        print(f"Error generating Q&A: {e}")
        return []

# Function to save Q&A in JSON Lines format
def save_as_jsonl(qa_data, output_file):
    try:
        with open(output_file, "w", encoding="utf-8") as f:
            for qa in qa_data:
                f.write(json.dumps(qa, ensure_ascii=False) + "\n")
        print(f"Q&A saved in {output_file}")
    except Exception as e:
        print(f"Error saving Q&A to file: {e}")

# File Paths
docx_file = r"C:\\Users\\riyag\\OneDrive\\Hexylon\\data pipeline\\HRC.docx"
output_jsonl = "output1.jsonl"

# Extract text from .docx
extracted_text = extract_text_from_docx(docx_file)

if extracted_text:
    qa_json = generate_qa_from_text(extracted_text)
    if qa_json:
        save_as_jsonl(qa_json, output_jsonl)
else:
    print("Text extraction failed. Cannot generate Q&A.")
