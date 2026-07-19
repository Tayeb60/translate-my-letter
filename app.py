import streamlit as st
import os
from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import datetime
from PIL import Image
import pytesseract
import pdfplumber

# Load environment variables
_ = load_dotenv(find_dotenv())

# Initialize the DeepSeek client
client = OpenAI(
    base_url="https://api.deepseek.com/v1",
    api_key=os.environ.get("OPENAI_API_KEY"),
)

current_date = datetime.datetime.now().date()

# --- Text Extraction Function ---
def extract_text_from_file(uploaded_file):
    """Extract text from PDF or image file."""
    file_extension = uploaded_file.name.split('.')[-1].lower()
    
    if file_extension == 'pdf':
        with pdfplumber.open(uploaded_file) as pdf:
            text = ""
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text
    elif file_extension in ['jpg', 'jpeg', 'png']:
        image = Image.open(uploaded_file)
        text = pytesseract.image_to_string(image)
        return text
    else:
        st.error(f"Unsupported file format: {file_extension}. Please upload a PDF or image file.")
        return None

# --- Translation Function ---
def translate_letter(text, target_language):
    """Translate the letter into the target language and explain what to do."""
    messages = [
        {
            "role": "system",
            "content": f"""
            You are a helpful assistant that translates official letters and explains them clearly. Today is {current_date}.
            
            The user is a {target_language} speaker living in the UK. They received an official letter in English. 
            Your task:
            1. Translate the letter into {target_language}. Be accurate and use simple language.
            2. Explain what the letter means in simple terms (in {target_language}).
            3. Tell the user what they need to do next (in {target_language}).
            4. If there is a deadline, highlight it clearly.
            
            Format your response as:
            ### Translation
            [Full translation in {target_language}]
            
            ### What This Means
            [Simple explanation in {target_language}]
            
            ### What To Do Next
            [Clear action steps in {target_language}]
            
            ### Deadline (if any)
            [Deadline in {target_language}]
            """
        },
        {
            "role": "user",
            "content": f"Here is the letter: {text}"
        }
    ]
    
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        temperature=0,
    )
    return response.choices[0].message.content

# --- Streamlit UI ---
st.set_page_config(page_title="Translate My Letter", page_icon="📄")

st.title("📄 Translate My Letter")
st.write("Upload a letter, and get it translated and explained in your language.")

# Language selection
target_language = st.selectbox(
    "Select your language:",
    ["French", "Arabic"]
)

# File upload
uploaded_file = st.file_uploader(
    "Upload your letter (PDF or photo):",
    type=['pdf', 'jpg', 'jpeg', 'png']
)

# Process the uploaded file
if uploaded_file is not None:
    with st.spinner("Reading and translating your letter..."):
        try:
            # Extract text from the uploaded file
            text = extract_text_from_file(uploaded_file)
            if text:
                st.success("Text extracted successfully!")
                with st.expander("Show extracted text"):
                    st.text(text)
                
                # Translate the letter
                translation = translate_letter(text, target_language)
                st.success("Translation complete!")
                st.markdown(translation)
            else:
                st.error("Could not extract text from the file. Please try again.")
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
else:
    st.info("Please upload a PDF or image file to get started.")

# How it works and feedback request
st.markdown("---")
st.markdown("""
### How It Works
1. Upload a photo or PDF of your letter.
2. Select your language (French or Arabic).
3. Get a full translation and simple explanation.
4. Know exactly what to do next.

### 📝 We Need Your Feedback!
After using this tool, please take a moment to share your thoughts:
- Was the translation accurate?
- Was the explanation clear?
- Did you understand what to do next?
- What would you change or improve?
- Would you pay £10 for this service?

Your feedback is invaluable in helping us improve this tool for everyone.
""")