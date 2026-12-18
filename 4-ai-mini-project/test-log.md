# Test Log – E-commerce Order Delay Explainer

## Test Environment
- Application: Streamlit
- Data processing: Pandas
- AI provider: Groq API
- Model: openai/gpt-oss-120b

## Test Cases

| No. | Test Scenario | Expected Result | Actual Result | Status |
|---|---|---|---|---|
| 1 | Upload valid CSV with 150 orders | Dataset loads successfully | Dataset loaded successfully | Pass |
| 2 | Upload empty CSV | Display validation error | To be tested | Pending |
| 3 | Upload CSV with missing columns | Display missing-column error | To be tested | Pending |
| 4 | Upload CSV with invalid dates | Display date validation error | To be tested | Pending |
| 5 | Order delivered before promised date | Delay should be zero | To be tested | Pending |
| 6 | Order delivered on promised date | Delay should be zero | To be tested | Pending |
| 7 | Order delivered after promised date | Calculate correct delay | To be tested | Pending |
| 8 | Order not yet delivered past promised date | Calculate current delay | To be tested | Pending |
| 9 | Generate customer message | Safe message within 60 words | Working in application | Pass |
| 10 | Generate AI logistics summary and classify reasons | AI insights and categories generated | Working in application | Pass |

## Prompt Improvement

Improvement: Updated the customer-message prompt to request neutral, empathetic customer-facing messages without exposing internal delay reasons.

Retest: Verified customer message generation after the prompt and model configuration changes.

## Responsible AI Checks

- Customer messages are limited to 60 words.
- Courier names are not allowed in customer-facing messages.
- Specific delivery dates are not allowed.
- Internal operational information is restricted.
- Only necessary information is sent to the AI.
- Pandas performs numerical calculations; AI is used for language generation and classification.

## Notes

All pending test cases must be executed before final submission. Test results are recorded based on actual application behaviour.