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

# --- Translation Function (Updated with Two Parts) ---
def translate_letter(text, target_language):
    """Translate the letter and provide a direct translation plus explanation."""
    messages = [
        {
            "role": "system",
            "content": f"""
            You are a professional translator and advisor. Today is {current_date}.
            
            The user is a {target_language} speaker in the UK. You must respond with TWO clear sections:
            
            SECTION 1: WORD-FOR-WORD TRANSLATION
            - Translate the ENTIRE letter literally into {target_language}.
            - Include every word and sentence in the exact order.
            - Do NOT add ANY explanation or advice here.
            - DO NOT change the tone or style. Just translate every word.
            
            SECTION 2: EXPLANATION & ADVICE
            - After the translation, provide a clear explanation of what the letter means.
            - Tell the user what they need to do next.
            - Highlight any deadlines.
            - Write this section in simple, clear {target_language}.
            
            USE THIS EXACT FORMAT (copy the headings exactly):
            
            ### WORD-FOR-WORD TRANSLATION
            [Your full, literal translation of the entire letter goes here. 
            Do NOT put anything else in this section.]
            
            ### WHAT THIS MEANS & WHAT TO DO
            [Your helpful explanation and advice goes here.]
            
            Here is an example for a simple letter in French:
            
            ### WORD-FOR-WORD TRANSLATION
            Cher Monsieur Martin,
            Nous vous écrivons pour vous informer que votre demande a été approuvée. 
            Vous recevrez une confirmation par courrier dans les 5 jours ouvrables.
            
            ### WHAT THIS MEANS & WHAT TO DO
            Cette lettre confirme que votre demande a été acceptée. 
            Vous devez attendre un courrier de confirmation dans les 5 jours. 
            Si vous ne le recevez pas, contactez le service client.
            """
        },
        {
            "role": "user",
            "content": f"Here is the letter. Follow the EXACT format shown in the example. Translate every word literally into {target_language}: {text}"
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

# --- Feedback Section ---
st.markdown("---")
st.markdown("""
### 📝 Feedback
Thank you for using Translate My Letter! Please share your thoughts:
- Was the translation accurate?
- Was the explanation clear?
- What would you improve?
""")

# --- How It Works ---
st.markdown("---")
st.markdown("""
### How It Works
1. Upload a photo or PDF of your letter.
2. Select your language (French or Arabic).
3. Get a full translation and simple explanation.
4. Know exactly what to do next.
""")
