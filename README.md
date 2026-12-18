
# E-commerce Order Delay Explainer

## Problem Statement
E-commerce businesses face delivery delays that affect customer satisfaction.
This application analyzes order data, identifies delayed deliveries and
generates customer-friendly apology messages using Generative AI.

## Tech Stack
- Python
- Streamlit
- Pandas
- Groq API
- LLM

## Dataset
The application uses a synthetic dataset containing 150 e-commerce orders.

Columns:
- order_id
- city
- courier
- order_date
- promised_date
- delivered_date
- delay_reason

## AI Workflow
1. Upload order data through Streamlit.
2. Validate and process CSV using Pandas.
3. Calculate delivery delays.
4. Analyze courier and city performance.
5. Generate customer messages using Groq.
6. Classify delay reasons into standard categories.
7. Validate customer messages for safety.
8. Export generated messages as CSV.

## AI Safety
- No internal notes in customer messages.
- No courier names or courier blame.
- No new delivery dates.
- Maximum 60 words per message.

## Testing
See test-log.md for test results.

## Deployment
Streamlit Community Cloud.

## Live Application
To be added after deployment.
