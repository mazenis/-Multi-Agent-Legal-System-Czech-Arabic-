"""
main.py - Czech Law AI Legal Agent

Entry point for the Czech law AI legal agent system.
"""

from fastapi import FastAPI, Request, Form
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from typing import Optional
import re
import os
import requests

app = FastAPI(title="Czech Law AI Legal Agent")

class LegalQuery(BaseModel):
    question: str
    context: Optional[str] = None

def detect_language(text: str) -> str:
    # Simple heuristic: check for Arabic characters
    if re.search(r"[\u0600-\u06FF]", text):
        return "ar"
    # Check for Czech diacritics (very basic)
    if re.search(r"[ěščřžýáíéúůóďťň]", text, re.IGNORECASE):
        return "cs"
    # Default to Czech
    return "cs"

def get_perplexity_answer(question: str, lang: str) -> str:
    api_key = os.getenv("PERPLEXITY_API_KEY")
    if not api_key:
        if lang == "ar":
            return "لم يتم تعيين مفتاح Perplexity API. الرجاء تعيين متغير البيئة PERPLEXITY_API_KEY."
        return "Perplexity API key not set. Set PERPLEXITY_API_KEY environment variable."

    if lang == "ar":
        system_prompt = "أنت مساعد قانوني خبير في قوانين جمهورية التشيك. أجب عن الأسئلة القانونية باللغة العربية بدقة ووضوح."
    else:
        system_prompt = "Jste právní asistent specializující se na české právo. Odpovídejte na právní dotazy v češtině jasně a přesně."

    url = "https://api.perplexity.ai/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    payload = {
        "model": "sonar-pro",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": question}
        ],
        "max_tokens": 512,
        "temperature": 0.2
    }
    try:
        resp = requests.post(url, headers=headers, json=payload, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        return data["choices"][0]["message"]["content"].strip()
    except requests.exceptions.HTTPError as e:
        try:
            error_detail = e.response.json()
            msg = error_detail.get('error', {}).get('message', str(e))
        except Exception:
            msg = str(e)
        if lang == "ar":
            return f"خطأ من Perplexity API: {msg}"
        return f"Perplexity API Error: {msg}"
    except Exception as e:
        if lang == "ar":
            return f"حدث خطأ أثناء الاتصال بـ Perplexity API: {type(e).__name__}: {e}"
        return f"Error from Perplexity API: {type(e).__name__}: {e}"

@app.post("/ask")
async def ask_legal_agent(query: LegalQuery):
    lang = detect_language(query.question)
    answer = get_perplexity_answer(query.question, lang)
    return {
        "answer": answer,
        "context": query.context,
        "language": lang
    }


# Simple HTML form for browser interaction
@app.get("/", response_class=HTMLResponse)
async def root():
    return """
    <html lang='en'>
    <head>
        <meta charset='utf-8'>
        <title>Czech Law AI Legal Agent</title>
        <style>
            body { font-family: Arial, sans-serif; max-width: 600px; margin: 2em auto; background: #f9f9f9; }
            h1 { color: #2c3e50; }
            textarea { width: 100%; height: 80px; }
            .answer { background: #e8f5e9; padding: 1em; border-radius: 5px; margin-top: 1em; }
            .error { background: #ffebee; color: #c62828; padding: 1em; border-radius: 5px; margin-top: 1em; }
        </style>
    </head>
    <body>
        <h1>Czech Law AI Legal Agent</h1>
        <form method="post" action="/ask-web">
            <label for="question">Enter your legal question (Czech or Arabic):</label><br>
            <textarea id="question" name="question" required></textarea><br>
            <button type="submit">Ask</button>
        </form>
    </body>
    </html>
    """

# Handle form POST and display answer in browser
@app.post("/ask-web", response_class=HTMLResponse)
async def ask_web(question: str = Form(...)):
    lang = detect_language(question)
    answer = get_perplexity_answer(question, lang)
    return f"""
    <html lang='en'>
    <head>
        <meta charset='utf-8'>
        <title>Czech Law AI Legal Agent</title>
        <style>
            body {{ font-family: Arial, sans-serif; max-width: 600px; margin: 2em auto; background: #f9f9f9; }}
            h1 {{ color: #2c3e50; }}
            textarea {{ width: 100%; height: 80px; }}
            .answer {{ background: #e8f5e9; padding: 1em; border-radius: 5px; margin-top: 1em; }}
            .error {{ background: #ffebee; color: #c62828; padding: 1em; border-radius: 5px; margin-top: 1em; }}
        </style>
    </head>
    <body>
        <h1>Czech Law AI Legal Agent</h1>
        <form method='post' action='/ask-web'>
            <label for='question'>Enter your legal question (Czech or Arabic):</label><br>
            <textarea id='question' name='question' required>{question}</textarea><br>
            <button type='submit'>Ask</button>
        </form>
        <div class='answer'><b>Answer ({'Arabic' if lang == 'ar' else 'Czech'}):</b><br>{answer}</div>
    </body>
    </html>
    """
