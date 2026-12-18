# AI Medical Assistant Bot

A Streamlit app based on the uploaded video. It includes:
- Medical chatbot
- Emergency warning phrase detection
- BMI calculator
- Daily health tip
- PDF medical report text extraction and optional AI explanation
- Dark dashboard and sidebar disclaimer

## 1. Open in VS Code
1. Extract this ZIP file.
2. Open the `ai_medical_assistant_bot` folder in VS Code.
3. Open Terminal → New Terminal.

## 2. Create and activate a virtual environment

### Windows PowerShell
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, run:
```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.venv\Scripts\Activate.ps1
```

## 3. Install packages
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## 4. Run the application
```powershell
streamlit run app.py
```
The app will open in your browser, usually at `http://localhost:8501`.

## 5. Enable Gemini AI (optional)
The BMI calculator, daily tip, PDF text extraction, and emergency phrase check work without an API key.
To enable AI chatbot answers and AI report explanations:

1. Get a Gemini API key from Google AI Studio.
2. Create a file named `.env` in this folder.
3. Add this line:
```env
GEMINI_API_KEY=PASTE_YOUR_API_KEY_HERE
```
4. Save the file and restart Streamlit.

Do not share your API key or upload your `.env` file to GitHub.

## Notes
- Report analysis works best with text-based PDFs. Scanned PDFs may need OCR and are not processed by this starter project.
- Emergency detection uses a small keyword list. It cannot diagnose, rule out an emergency, or replace emergency services.
- The chatbot is for general health education only, not diagnosis or treatment.
