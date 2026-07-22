import streamlit as st
import os
from openai import OpenAI
from dotenv import load_dotenv, find_dotenv
import datetime
from PIL import Image
import pytesseract
import pdfplumber
from fpdf import FPDF
import tempfile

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

# --- Function 1: Word-for-Word Translation ---
def get_word_for_word_translation(text, target_language):
    """Get a literal, word-for-word translation of the letter."""
    messages = [
        {
            "role": "system",
            "content": f"""
            You are a translator. Your ONLY task is to translate the following text into {target_language}.
            
            INSTRUCTIONS:
            - Translate EVERY word and sentence literally.
            - Do NOT add any explanation, advice, or extra text.
            - Do NOT change the meaning or tone.
            - Just translate exactly what is written.
            
            OUTPUT FORMAT:
            Translate the text directly. No headings, no extra text.
            """
        },
        {
            "role": "user",
            "content": f"Translate this text literally into {target_language}. Only give the translation, nothing else:\n\n{text}"
        }
    ]
    
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        temperature=0,
    )
    return response.choices[0].message.content

# --- Function 2: Explanation and Advice ---
def get_explanation_and_advice(text, target_language):
    """Get a clear explanation and advice about the letter."""
    messages = [
        {
            "role": "system",
            "content": f"""
            You are a helpful advisor. Today is {current_date}.
            The user is a {target_language} speaker who has received an official letter in English.
            
            Based on the content of the letter, provide a helpful explanation and clear advice in {target_language}.
            Explain what the letter means in simple terms.
            Tell the user what they need to do next.
            If there is a deadline, highlight it clearly.
            """
        },
        {
            "role": "user",
            "content": f"Provide a clear explanation and advice about this letter in {target_language}:\n\n{text}"
        }
    ]
    
    response = client.chat.completions.create(
        model="deepseek-chat",
        messages=messages,
        temperature=0,
    )
    return response.choices[0].message.content

# --- PDF Creation Function ---
def create_pdf(direct_translation, explanation, target_language):
    """Create a professional PDF containing the translation and explanation."""
    pdf = FPDF()
    pdf.add_page()
    
    # Use a standard Unicode font (Helvetica is safe for French and Arabic)
    pdf.set_font("Helvetica", size=12)
    
    # Add a title
    pdf.set_font("Helvetica", style='B', size=16)
    pdf.cell(200, 10, txt="Translate My Letter - Official Document Translation", ln=True, align='C')
    pdf.ln(10)
    
    # Add date
    pdf.set_font("Helvetica", size=10)
    pdf.cell(200, 10, txt=f"Date: {datetime.datetime.now().strftime('%d %B %Y')}", ln=True, align='R')
    pdf.ln(10)
    
    # Add the Word-for-Word Translation section
    pdf.set_font("Helvetica", style='B', size=14)
    pdf.cell(200, 10, txt=f"Word-for-Word Translation ({target_language})", ln=True)
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 10, txt=direct_translation)
    pdf.ln(10)
    
    # Add the Explanation and Advice section
    pdf.set_font("Helvetica", style='B', size=14)
    pdf.cell(200, 10, txt=f"What This Means & What To Do ({target_language})", ln=True)
    pdf.set_font("Helvetica", size=12)
    pdf.multi_cell(0, 10, txt=explanation)
    
    # Save to a temporary file
    with tempfile.NamedTemporaryFile(delete=False, suffix=".pdf") as tmp_file:
        pdf.output(tmp_file.name)
        return tmp_file.name

# --- Streamlit UI ---
st.set_page_config(
    page_title="Translate My Letter - Official Document Translation",
    page_icon="📄",
    layout="centered",
    initial_sidebar_state="collapsed"
)

# --- NEW: Introduction Section (Your Landing Page) ---
st.markdown("""
# 📄 Translate My Letter
### Upload your official UK letter and get a **word-for-word translation** and a **clear explanation** in French or Arabic.
**Trusted by French and Arabic speakers in the UK.**  
**Free to use.** Your document stays private.
""")

# --- Language Selection and File Upload ---
st.write("---")  # A visual separator

col1, col2 = st.columns([1, 1])
with col1:
    target_language = st.selectbox(
        "Select your language:",
        ["French", "Arabic"]
    )

with col2:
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
                
                # --- Step 1: Get word-for-word translation ---
                with st.spinner("Getting word-for-word translation..."):
                    direct_translation = get_word_for_word_translation(text, target_language)
                
                # --- Step 2: Get explanation and advice ---
                with st.spinner("Getting explanation and advice..."):
                    explanation = get_explanation_and_advice(text, target_language)
                
                st.success("Translation complete!")
                
                # Display the results with clear separation
                st.markdown("---")
                st.markdown("### 📝 WORD-FOR-WORD TRANSLATION")
                st.markdown(direct_translation)

                st.markdown("---")
                st.markdown("### 💡 WHAT THIS MEANS & WHAT TO DO")
                st.markdown(explanation)
                st.markdown("---")

                # --- PDF Download Button ---
                if st.button("📥 Download as PDF"):
                    pdf_path = create_pdf(direct_translation, explanation, target_language)
                    with open(pdf_path, "rb") as file:
                        st.download_button(
                            label="Click here to download your PDF",
                            data=file,
                            file_name=f"translation_{target_language}_{datetime.datetime.now().strftime('%Y%m%d')}.pdf",
                            mime="application/pdf"
                        )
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