# 2 – AI Coding: Bug Report and Fix

## 1. AI-Written Code

The `app.py` file in my mini-project was developed with AI assistance.

It contains:
- Streamlit dashboard and CSV upload functionality.
- Pandas-based order delay calculations.
- Groq API integration.
- Customer-friendly delay message generation.
- AI-powered courier summaries.
- Delay reason classification.
- Output validation and CSV export.

## 2. Bug Found: Groq Model Not Found

**Problem:**

During application testing, the Groq API returned a `404 model_not_found` error because the configured model, `llama-3.3-70b-versatile`, was unavailable.

**How I found it:**

I ran the Streamlit application and tried to use its AI features. The error message showed that the configured model could not be found.

**Fix:**

I updated the model configuration in the `.env` file to:

`GROQ_MODEL=openai/gpt-oss-120b`

I also ensured that the application used the updated model configuration.

## 3. Verification

After updating the model configuration, I ran the application again.

The AI customer message generation, courier summary, and delay reason classification features worked successfully.

## 4. What I Learned

I learned that API integration depends on correct model configuration and that error messages are useful for identifying problems. I also learned to verify AI-generated code by running the application and checking its actual behaviour.
