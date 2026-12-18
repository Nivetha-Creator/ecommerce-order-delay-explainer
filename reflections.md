# 5 – Reflection

## 1. What AI Did Well

AI helped me understand the project requirements, generate Python and Streamlit code, create sample datasets, and integrate Groq AI for customer message generation, courier delay summaries, and delay-reason classification.

It also helped me improve prompts and understand how to structure the application.

## 2. Where AI Failed

During development, I faced issues with Groq API configuration and model availability. Some generated customer messages also failed the required validation checks, particularly the 60-word limit and safety requirements.

I had to review the errors and modify the implementation before the features worked correctly.

## 3. What I Learned

I learned how to:
- Build an application using Streamlit.
- Process and analyse CSV data using Pandas.
- Integrate a language model through the Groq API.
- Improve prompts to produce more useful responses.
- Validate AI-generated output.
- Handle API errors and configuration issues.
- Protect API keys using environment variables.

## 4. What I Would Do Differently

In future projects, I would define the requirements and validation rules before generating the code. I would test individual features earlier, improve prompts systematically, and maintain clearer documentation of errors, fixes, and test results.

## 5. Final Reflection

This assignment helped me understand that AI is a useful development assistant, but its output should not be accepted without review. I learned the importance of testing, debugging, prompt improvement, and responsible AI usage while building a practical application.