# 1 – Prompt Templates: Five Structured Prompts

Each improved prompt uses a defined role, context, task, constraints, and expected output.

## Prompt 1 – Customer Delay Message

**Original weak prompt:**

Write a message about a delayed order.

**Improved prompt:**

**Role:** You are a professional e-commerce customer support representative.

**Context:** A customer's order has been delayed. You are provided with limited order information, such as order ID and delay status.

**Task:** Generate a polite and empathetic customer notification explaining that the order is delayed.

**Constraints:**
- Maximum 60 words.
- Do not mention courier names.
- Do not reveal internal operational notes.
- Do not provide a new delivery date.
- Do not invent information.

**Output Format:** Return only the customer-facing message in simple, professional English.

**Measured Result:**

The customer message feature worked successfully after prompt and implementation improvements. The application checks the word limit and screens for dates and courier names.

---

## Prompt 2 – Courier Performance Summary

**Original weak prompt:**

Which courier has the most delays?

**Improved prompt:**

**Role:** You are an e-commerce data analyst.

**Context:** You receive courier-level statistics calculated using Pandas, including total orders, delayed orders, and delay rates.

**Task:** Analyse the supplied statistics and identify courier performance patterns.

**Constraints:**
- Use only the supplied statistics.
- Do not invent figures.
- Do not make unsupported assumptions.
- Avoid blaming individual couriers.

**Output Format:** Provide a concise summary with the main findings and supporting figures.

**Measured Result:**

The Groq AI courier summary feature was tested successfully using calculated statistics from the application.

---

## Prompt 3 – Delay Reason Classification

**Original weak prompt:**

Classify these delay reasons.

**Improved prompt:**

**Role:** You are an e-commerce logistics classification specialist.

**Context:** You receive individual order delay reasons from an e-commerce dataset.

**Task:** Assign each reason to one standard category:
- Weather
- Logistics
- Transportation
- Inventory
- Operational
- Other

**Constraints:**
- Classify using the meaning of the supplied reason.
- Do not create additional categories.
- Do not invent missing information.
- Return valid JSON only.

**Output Format:**

{
  "reason": "Heavy rainfall affected transportation",
  "category": "Weather"
}

**Measured Result:**

The reason classification feature successfully generated structured results, and the application validated the returned JSON.

---

## Prompt 4 – Streamlit Application Development

**Original weak prompt:**

Build an order delay dashboard.

**Improved prompt:**

**Role:** You are a senior Python and Streamlit developer.

**Context:** An e-commerce business needs a dashboard to analyse delayed orders using a CSV dataset.

**Task:** Develop a Streamlit application with:
- CSV file upload.
- Dataset preview and validation.
- Delay calculations using Pandas.
- Courier and city performance analysis.
- Charts and key performance indicators.
- AI-generated customer messages.
- CSV export.

**Constraints:**
- Use Pandas for numerical calculations.
- Use Groq AI for language-based tasks.
- Handle missing columns and invalid inputs.
- Keep API keys outside the source code.

**Output Format:** Provide modular Python code with clear function names and appropriate error handling.

**Measured Result:**

The Streamlit dashboard was implemented and successfully displayed the 150-order sample dataset and its analysis features.

---

## Prompt 5 – Debugging Groq API Integration

**Original weak prompt:**

Fix my Groq API error.

**Improved prompt:**

**Role:** You are an experienced Python API debugging engineer.

**Context:** A Streamlit application uses the Groq API for customer message generation, courier summaries, and reason classification. The application returns an API model-not-found error.

**Task:** Identify the likely cause and recommend the smallest safe change to restore API functionality.

**Constraints:**
- Do not expose API keys.
- Do not remove existing application features.
- Preserve existing validation logic.
- Explain the cause and the proposed fix.

**Output Format:**
1. Error explanation.
2. Root cause.
3. Corrected configuration or code.
4. Verification steps.

**Measured Result:**

The application initially returned a model-not-found error for the configured model. Updating the model configuration to `openai/gpt-oss-120b` resolved the issue, and the AI features subsequently worked.

---

## Overall Reflection

Structured prompts produced clearer instructions by defining the AI's role, providing relevant context, specifying the task, and setting constraints and output formats. This helped me understand the importance of prompt engineering in building reliable AI applications.