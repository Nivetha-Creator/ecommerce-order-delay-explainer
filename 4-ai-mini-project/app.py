
import streamlit as st
import pandas as pd
import json
import os
import re
from pathlib import Path
from dotenv import load_dotenv
from groq import Groq

# --------------------------------------------------
# 1. APPLICATION CONFIGURATION
# --------------------------------------------------

st.set_page_config(
    page_title="E-commerce Order Delay Explainer",
    page_icon="📦",
    layout="wide"
)

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "data" / "orders.csv"

REQUIRED_COLUMNS = [
    "order_id",
    "city",
    "courier",
    "order_date",
    "promised_date",
    "delivered_date",
    "delay_reason"
]

# --------------------------------------------------
# 2. GROQ API CONFIGURATION
# --------------------------------------------------

def get_api_key():
    try:
        key = st.secrets.get("GROQ_API_KEY", "")
        if key:
            return key
    except Exception:
        pass

    return os.getenv("GROQ_API_KEY", "")


def get_client():
    api_key = get_api_key()

    if not api_key:
        raise ValueError(
            "Groq API key not found. "
            "Configure it in .env or Streamlit Secrets."
        )

    return Groq(api_key=api_key)


MODEL = os.getenv(
    "GROQ_MODEL",
    "openai/gpt-oss-120b"
)


def call_groq(prompt, max_tokens=300):
    client = get_client()

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ],
        temperature=0.3,
        max_tokens=max_tokens
    )

    return response.choices[0].message.content.strip()


def load_prompt(filename):
    path = BASE_DIR / "prompts" / filename
    return path.read_text(encoding="utf-8")


# --------------------------------------------------
# 3. CSV VALIDATION
# --------------------------------------------------

def validate_csv(df):

    if df.empty:
        raise ValueError("The uploaded CSV is empty.")

    missing = [
        col for col in REQUIRED_COLUMNS
        if col not in df.columns
    ]

    if missing:
        raise ValueError(
            f"Missing required columns: {', '.join(missing)}"
        )

    if df["order_id"].isna().any():
        raise ValueError("Order IDs cannot be empty.")

    if df["order_id"].duplicated().any():
        raise ValueError("Duplicate order IDs found.")

    if df[["city", "courier", "delay_reason"]].isna().any().any():
        raise ValueError(
            "City, courier and delay reason cannot be empty."
        )

    for col in ["order_date", "promised_date", "delivered_date"]:
        df[col] = pd.to_datetime(
            df[col],
            errors="coerce"
        )

    if df["order_date"].isna().any():
        raise ValueError("Invalid or missing order dates found.")

    if df["promised_date"].isna().any():
        raise ValueError("Invalid or missing promised dates found.")

    if (df["order_date"] > df["promised_date"]).any():
        raise ValueError(
            "An order date cannot be after its promised date."
        )

    if (df["delivered_date"].dropna() < df.loc[
        df["delivered_date"].notna(), "order_date"
    ]).any():
        raise ValueError(
            "A delivery date cannot be before its order date."
        )

    return df


# --------------------------------------------------
# 4. DELAY CALCULATION USING PANDAS
# --------------------------------------------------

def calculate_delays(df):

    df = df.copy()

    today = pd.Timestamp.today().normalize()

    reference_date = df["delivered_date"].fillna(today)

    raw_delay = (
        reference_date - df["promised_date"]
    ).dt.days

    # Early and on-time orders have zero delay.
    df["delay_days"] = raw_delay.clip(lower=0)

    # An order is delayed only if its delay is greater than zero.
    df["is_delayed"] = df["delay_days"] > 0

    return df


# --------------------------------------------------
# 5. COURIER AND CITY STATISTICS
# --------------------------------------------------

def calculate_statistics(df, column):

    result = (
        df.groupby(column)
        .agg(
            total_orders=("order_id", "count"),
            delayed_orders=("is_delayed", "sum"),
            average_delay=("delay_days", "mean")
        )
        .reset_index()
    )

    result["delay_rate"] = (
        result["delayed_orders"]
        / result["total_orders"] * 100
    )

    result["average_delay"] = (
        result["average_delay"].round(2)
    )

    result["delay_rate"] = (
        result["delay_rate"].round(2)
    )

    return result.sort_values(
        "delay_rate",
        ascending=False
    )


# --------------------------------------------------
# 6. CUSTOMER MESSAGE SAFETY VALIDATION
# --------------------------------------------------

def contains_date(message):
    """Return True only when the message contains a calendar-like date."""
    patterns = [
        r"\b\d{1,2}[/-]\d{1,2}[/-]\d{2,4}\b",
        r"\b\d{4}-\d{1,2}-\d{1,2}\b",
        r"\b(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)\s+\d{1,2}(?:st|nd|rd|th)?(?:,?\s+\d{4})?\b",
        r"\b\d{1,2}(?:st|nd|rd|th)?\s+(?:jan(?:uary)?|feb(?:ruary)?|mar(?:ch)?|apr(?:il)?|may|jun(?:e)?|jul(?:y)?|aug(?:ust)?|sep(?:tember)?|oct(?:ober)?|nov(?:ember)?|dec(?:ember)?)(?:\s+\d{4})?\b"
    ]
    return any(
        re.search(pattern, message, re.IGNORECASE)
        for pattern in patterns
    )


def is_safe_message(message, couriers):
    """Return True only for short, neutral customer-facing updates."""
    if not isinstance(message, str):
        return False

    message = message.strip()
    if not message or len(message.split()) > 60:
        return False

    if contains_date(message):
        return False

    # Never disclose a courier/ delivery partner name.
    for courier in couriers:
        courier_name = str(courier).strip()
        if courier_name:
            pattern = r"(?<![A-Za-z0-9])" + re.escape(courier_name) + r"(?![A-Za-z0-9])"
            if re.search(pattern, message, re.IGNORECASE):
                return False

    # Reject clearly internal operational notes, not ordinary customer language.
    internal_phrases = [
        r"\binternal notes?\b",
        r"\bwarehouse backlog\b",
        r"\baddress verification required\b",
        r"\baddress verification\b",
        r"\boperational backlog\b",
        r"\binventory shortage\b",
        r"\broute reassignment\b",
        r"\bstaff shortage\b",
        r"\bcourier fault\b",
        r"\bcourier negligence\b",
        r"\bthe courier is responsible\b",
    ]
    return not any(
        re.search(phrase, message, re.IGNORECASE)
        for phrase in internal_phrases
    )


def generate_customer_message(reason, couriers):
    """Generate a neutral customer update and validate required safety rules."""
    # Keep the assignment prompt in use, but do not send internal operational
    # notes to the model. A neutral prompt avoids leaking the internal reason.
    prompt_template = load_prompt("customer_message.txt")
    prompt = (
        prompt_template.format(reason="an order delay")
        + "\nWrite exactly one short, natural customer-facing message. "
        + "Apologize for the inconvenience and thank the customer for their patience. "
        + "Do not explain the cause or invent actions, compensation, or facts. "
        + "Do not mention any courier or delivery company. "
        + "Do not include dates, weekdays, times, durations, or delivery estimates. "
        + "Use 20 to 40 words. Output only the message, with no heading or quotation marks."
    )

    last_issue = "The response did not pass the safety checks."

    for attempt in range(3):
        # Reasoning models may use tokens internally before producing the answer;
        # 100 tokens was too restrictive and could result in an empty response.
        message = call_groq(prompt, max_tokens=400)
        message = (message or "").strip()
        message = re.sub(
            r"^(?:customer message|message)\s*:\s*", "", message,
            flags=re.IGNORECASE
        ).strip().strip('"').strip("'").strip()

        if is_safe_message(message, couriers):
            return message

        if not message:
            last_issue = "The model returned an empty response."
        elif len(message.split()) > 60:
            last_issue = "The response exceeded the 60-word limit."
        elif contains_date(message):
            last_issue = "The response included a date or delivery timeline."
        elif any(
            re.search(
                r"(?<![A-Za-z0-9])" + re.escape(str(c).strip()) + r"(?![A-Za-z0-9])",
                message, re.IGNORECASE
            )
            for c in couriers if str(c).strip()
        ):
            last_issue = "The response mentioned a courier company."
        else:
            last_issue = "The response did not meet the customer-facing message rules."

        prompt = (
            "Try again. Return only one customer-facing apology of 20 to 40 words. "
            "Say the order is delayed, apologize, and thank the customer for their patience. "
            "Do not state why it is delayed. Do not mention couriers, companies, dates, "
            "weekdays, times, durations, estimates, or promises. Do not invent facts."
        )

    raise ValueError(
        "Groq could not generate a message that passed the safety checks after 3 attempts. "
        "Last validation issue: " + last_issue
    )


# --------------------------------------------------
# 8. AI COURIER AND CITY SUMMARY
# --------------------------------------------------

def generate_ai_summary(courier_stats, city_stats):

    template = load_prompt("courier_summary.txt")

    statistics = {
        "courier_statistics": courier_stats.to_dict(
            orient="records"
        ),
        "city_statistics": city_stats.to_dict(
            orient="records"
        )
    }

    prompt = template.format(
        statistics=json.dumps(statistics, indent=2)
    )

    return call_groq(
        prompt,
        max_tokens=500
    )

# --------------------------------------------------
# 9. AI DELAY REASON CLASSIFICATION
# --------------------------------------------------

def classify_reason(reason):

    template = load_prompt("reason_classification.txt")

    allowed_categories = {
        "Weather",
        "Logistics",
        "Transportation",
        "Inventory",
        "Operational",
        "Other"
    }

    prompt = (
        template.format(reason=reason)
        + "\n\nIMPORTANT OUTPUT RULES:\n"
        + "Return exactly one valid JSON object.\n"
        + "Do not include Markdown code fences.\n"
        + "Do not include explanations outside the JSON.\n"
        + "Use double quotes for all JSON keys and string values.\n"
        + "The JSON must contain exactly these two keys: "
        + '"category" and "reason".\n'
        + "The category must be one of: "
        + ", ".join(sorted(allowed_categories))
        + ".\n"
        + 'Example: {"category": "Weather", '
        + '"reason": "Weather-related disruption"}\n'
        + "Internal delay reason: " + str(reason)
    )

    last_error = None

    # Retry up to 3 times if the AI returns invalid JSON.
    for attempt in range(3):

        try:
            response = call_groq(
                prompt,
                max_tokens=300
            )

            if not response:
                raise ValueError("Empty response from Groq.")

            # Remove accidental Markdown code fences.
            cleaned = re.sub(
                r"```(?:json)?",
                "",
                response,
                flags=re.IGNORECASE
            ).replace("```", "").strip()

            # Extract the first JSON object, even if extra text exists.
            decoder = json.JSONDecoder()
            result = None

            for index, character in enumerate(cleaned):
                if character == "{":
                    try:
                        result, _ = decoder.raw_decode(
                            cleaned[index:]
                        )
                        break
                    except json.JSONDecodeError:
                        continue

            if result is None:
                raise ValueError(
                    "No valid JSON object found in AI response."
                )

            # Validate the response structure.
            if not isinstance(result, dict):
                raise ValueError("AI response is not a JSON object.")

            if set(result.keys()) != {"category", "reason"}:
                raise ValueError(
                    "JSON must contain only category and reason."
                )

            category = result["category"]
            classification = result["reason"]

            if not isinstance(category, str):
                raise ValueError("Category must be a string.")

            if not isinstance(classification, str):
                raise ValueError("Reason must be a string.")

            category = category.strip()
            classification = classification.strip()

            if category not in allowed_categories:
                raise ValueError(
                    f"Invalid category returned: {category}"
                )

            if not classification:
                raise ValueError("Classification reason is empty.")

            return {
                "category": category,
                "reason": classification
            }

        except (json.JSONDecodeError, ValueError) as error:

            last_error = str(error)

            # Ask the model to correct its previous response.
            prompt = (
                "Classify this e-commerce order delay reason:\n"
                + str(reason)
                + "\nReturn ONLY one valid JSON object.\n"
                + 'Format: {"category": "Weather", '
                + '"reason": "Weather-related disruption"}\n'
                + "Allowed categories: "
                + ", ".join(sorted(allowed_categories))
                + ". Use double quotes. No Markdown or extra text."
            )

    raise ValueError(
        f"Classification failed after 3 attempts. "
        f"Last error: {last_error}"
    )



# --------------------------------------------------
# 10. PROFESSIONAL LIGHT-THEME APPLICATION INTERFACE
# --------------------------------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }

    .stApp {
        background: #F6F8FB;
        color: #172B4D;
    }

    [data-testid="stHeader"] {
        background: rgba(246, 248, 251, 0.92);
    }

    [data-testid="stSidebar"] {
        background: #FFFFFF;
        border-right: 1px solid #E5EAF1;
    }

    [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
        color: #52647A;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 2.5rem;
        max-width: 1440px;
    }

    .hero {
        background: linear-gradient(115deg, #173B63 0%, #245B8F 100%);
        padding: 1.65rem 1.8rem;
        border-radius: 18px;
        color: white;
        margin-bottom: 1.4rem;
        box-shadow: 0 8px 24px rgba(23, 59, 99, 0.12);
    }

    .hero h1 {
        color: white;
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0 0 .35rem 0;
        letter-spacing: -0.6px;
    }

    .hero p {
        color: #DCE9F6;
        margin: 0;
        font-size: .98rem;
    }

    .section-intro {
        color: #64748B;
        margin-top: -0.55rem;
        margin-bottom: 1rem;
        font-size: .92rem;
    }

    div[data-testid="stMetric"] {
        background: #FFFFFF;
        border: 1px solid #E5EAF1;
        border-radius: 14px;
        padding: 16px 18px;
        box-shadow: 0 3px 12px rgba(24, 48, 80, 0.035);
    }

    div[data-testid="stMetricLabel"] {
        color: #61738A;
        font-weight: 600;
    }

    div[data-testid="stMetricValue"] {
        color: #183B63;
        font-weight: 700;
    }

    div[data-testid="stTabs"] button {
        font-weight: 600;
    }

    div[data-testid="stDataFrame"], div[data-testid="stTable"] {
        border: 1px solid #E5EAF1;
        border-radius: 12px;
        overflow: hidden;
    }

    .stButton > button, .stDownloadButton > button {
        border-radius: 9px;
        font-weight: 600;
        min-height: 2.65rem;
    }

    .stButton > button[kind="primary"] {
        background: #245B8F;
        border-color: #245B8F;
    }

    div[data-testid="stAlert"] {
        border-radius: 10px;
    }

    hr {
        border-color: #E5EAF1;
    }
    </style>
    """,
    unsafe_allow_html=True
)

# Sidebar: data source and upload
st.sidebar.markdown("## 📦 OrderPulse")
st.sidebar.caption("E-commerce Order Intelligence")
st.sidebar.divider()
st.sidebar.markdown("### Upload order data")

uploaded_file = st.sidebar.file_uploader(
    "Choose an orders CSV file",
    type=["csv"],
    help="Upload a CSV containing all seven required order columns."
)

st.sidebar.caption(
    "Required: order_id, city, courier, order_date, "
    "promised_date, delivered_date, delay_reason"
)

# Load uploaded file or bundled sample dataset.
try:
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        data_source_label = f"Uploaded file: {uploaded_file.name}"
    elif DATA_PATH.exists():
        df = pd.read_csv(DATA_PATH)
        data_source_label = "Using the bundled sample dataset"
    else:
        st.warning("Upload an orders CSV file to begin.")
        st.stop()

    df = validate_csv(df)
    df = calculate_delays(df)

except Exception as error:
    st.error(f"Unable to load this dataset: {error}")
    st.info("Check that the CSV contains the seven required columns and valid dates.")
    st.stop()

# Prepare all calculated values with Pandas.
total_orders = len(df)
delayed_orders = int(df["is_delayed"].sum())
on_time_orders = total_orders - delayed_orders
delay_rate = (delayed_orders / total_orders * 100) if total_orders else 0
average_delay = (
    df.loc[df["is_delayed"], "delay_days"].mean()
    if delayed_orders else 0
)

courier_stats = calculate_statistics(df, "courier")
city_stats = calculate_statistics(df, "city")
delayed_df = df[df["is_delayed"]].copy()

# Hero header
st.markdown(
    """
    <div class="hero">
        <h1>Order Delay Intelligence</h1>
        <p>Monitor delivery performance, understand delay patterns,
        and create safer customer updates with AI.</p>
    </div>
    """,
    unsafe_allow_html=True
)

source_col, status_col = st.columns([3, 1])
with source_col:
    st.caption(f"📁 {data_source_label}")
with status_col:
    st.caption("🟢 Dataset loaded and validated")

# KPI cards
st.markdown("### Order overview")
st.markdown(
    '<p class="section-intro">A snapshot of delivery performance across the selected dataset.</p>',
    unsafe_allow_html=True
)

metric_cols = st.columns(4)
metric_cols[0].metric("Total orders", f"{total_orders:,}")
metric_cols[1].metric("Delayed orders", f"{delayed_orders:,}")
metric_cols[2].metric("On-time / not delayed", f"{on_time_orders:,}")
metric_cols[3].metric("Delay rate", f"{delay_rate:.2f}%")

st.caption(f"Average delay among delayed orders: **{average_delay:.2f} days**")
st.divider()

# Tabs keep the dashboard organised while preserving all features.
overview_tab, insights_tab, messages_tab, classification_tab = st.tabs(
    ["📊 Performance", "🤖 AI insights", "✉️ Customer messages", "🏷️ Reason classification & export"]
)

with overview_tab:
    st.markdown("### Courier performance")
    st.markdown(
        '<p class="section-intro">Compare order volume, delayed orders and average delay by courier.</p>',
        unsafe_allow_html=True
    )
    courier_left, courier_right = st.columns([1.15, 1])
    with courier_left:
        st.dataframe(
            courier_stats,
            use_container_width=True,
            hide_index=True
        )
    with courier_right:
        st.markdown("**Delay rate by courier (%)**")
        st.bar_chart(courier_stats.set_index("courier")["delay_rate"])

    st.divider()
    st.markdown("### City performance")
    st.markdown(
        '<p class="section-intro">Identify cities with the highest delivery delay rates.</p>',
        unsafe_allow_html=True
    )
    city_left, city_right = st.columns([1.15, 1])
    with city_left:
        st.dataframe(
            city_stats,
            use_container_width=True,
            hide_index=True
        )
    with city_right:
        st.markdown("**Delay rate by city (%)**")
        st.bar_chart(city_stats.set_index("city")["delay_rate"])

    with st.expander("Preview order dataset"):
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.caption(f"Showing {len(df)} validated orders and {len(df.columns)} columns.")

with insights_tab:
    st.markdown("### AI logistics insights")
    st.markdown(
        '<p class="section-intro">Groq analyses aggregated Pandas statistics, not the complete raw order file.</p>',
        unsafe_allow_html=True
    )

    if st.button("Generate AI summary", type="primary", key="generate_ai_summary"):
        try:
            with st.spinner("Analysing courier and city statistics..."):
                summary = generate_ai_summary(courier_stats, city_stats)
            st.session_state["ai_summary"] = summary
        except Exception as error:
            st.error(f"AI summary failed: {error}")

    if st.session_state.get("ai_summary"):
        st.success("AI logistics summary generated.")
        st.markdown(st.session_state["ai_summary"])
    else:
        st.info("Select Generate AI summary to view the analysis.")

with messages_tab:
    st.markdown("### Customer message generator")
    st.markdown(
        '<p class="section-intro">Generate a customer-friendly update without exposing internal notes, courier names or delivery dates.</p>',
        unsafe_allow_html=True
    )

    if delayed_df.empty:
        st.info("There are currently no delayed orders in this dataset.")
    else:
        selected_order = st.selectbox(
            "Select a delayed order",
            delayed_df["order_id"].tolist(),
            key="selected_delayed_order"
        )
        order = delayed_df[delayed_df["order_id"] == selected_order].iloc[0]

        info_col1, info_col2 = st.columns(2)
        info_col1.metric("Selected order", str(order["order_id"]))
        info_col2.metric("Delay duration", f"{int(order['delay_days'])} days")
        st.caption(f"City: {order['city']}")

        if st.button("Generate customer message", type="primary"):
            try:
                with st.spinner("Generating and validating the customer message..."):
                    message = generate_customer_message(
                        order["delay_reason"],
                        df["courier"].unique().tolist()
                    )
                st.session_state.setdefault("messages", {})
                st.session_state["messages"][selected_order] = message
            except Exception as error:
                st.error(f"Message generation failed: {error}")

        existing_message = st.session_state.get("messages", {}).get(selected_order)
        if existing_message:
            st.success("Customer message passed the safety checks.")
            with st.container(border=True):
                st.write(existing_message)
            st.caption(f"{len(existing_message.split())} words")

    st.divider()
    st.markdown("### Bulk message generation")
    st.caption("Generate validated customer messages for every delayed order. This may use multiple Groq API calls.")

    if st.button("Generate all delayed messages", key="generate_all_messages"):
        if delayed_df.empty:
            st.info("There are no delayed orders to process.")
        else:
            messages = {}
            progress = st.progress(0)
            failed = []
            couriers_list = df["courier"].unique().tolist()

            for index, (_, order_row) in enumerate(delayed_df.iterrows()):
                try:
                    messages[order_row["order_id"]] = generate_customer_message(
                        order_row["delay_reason"],
                        couriers_list
                    )
                except Exception as error:
                    failed.append(f"{order_row['order_id']}: {error}")
                progress.progress((index + 1) / len(delayed_df))

            st.session_state["messages"] = messages
            if failed:
                st.warning(f"{len(failed)} messages could not be generated.")
                for item in failed:
                    st.write(item)
            st.success(f"Generated {len(messages)} safe customer messages.")

with classification_tab:
    st.markdown("### AI delay reason classification")
    st.markdown(
        '<p class="section-intro">Map internal delay notes into standard categories.</p>',
        unsafe_allow_html=True
    )

    if st.button("Classify delay reasons", type="primary"):
        unique_reasons = df["delay_reason"].dropna().unique()
        classifications = []
        errors = []

        with st.spinner("Classifying unique delay reasons..."):
            for reason in unique_reasons:
                try:
                    result = classify_reason(reason)
                    classifications.append({
                        "Internal Reason": reason,
                        "Category": result["category"],
                        "Classification": result["reason"]
                    })
                except Exception as error:
                    errors.append(f"{reason}: {error}")

        st.session_state["classifications"] = classifications
        st.session_state["classification_errors"] = errors

    classifications = st.session_state.get("classifications", [])
    errors = st.session_state.get("classification_errors", [])

    if classifications:
        st.dataframe(
            pd.DataFrame(classifications),
            use_container_width=True,
            hide_index=True
        )
    elif not errors:
        st.info("Select Classify delay reasons to run the AI classification.")

    if errors:
        st.warning(f"{len(errors)} classifications failed.")
        with st.expander("View classification errors"):
            for item in errors:
                st.write(item)

    st.divider()
    st.markdown("### Export customer messages")
    messages = st.session_state.get("messages", {})

    if messages:
        export_df = delayed_df[
            delayed_df["order_id"].isin(messages.keys())
        ][["order_id", "delay_days"]].copy()

        export_df["customer_message"] = export_df["order_id"].map(messages)
        csv_data = export_df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download customer messages CSV",
            data=csv_data,
            file_name="customer_messages.csv",
            mime="text/csv",
            type="primary"
        )
        st.caption(f"{len(export_df)} generated customer messages ready for export.")
    else:
        st.info("Generate customer messages in the Customer messages tab before downloading.")

# Footer
st.divider()
st.caption(
    "AI-18 | E-commerce Order Delay Explainer | "
    "Built with Streamlit, Pandas and Groq API"
)
