
import os
import re
import json
from datetime import date

import streamlit as st
import pandas as pd
from dotenv import load_dotenv
from sarvamai import SarvamAI


# =====================================
# 1. PAGE CONFIGURATION
# =====================================

st.set_page_config(
    page_title="SpendSmart AI",
    page_icon="💰",
    layout="wide"
)


# =====================================
# 2. SARVAM AI CONNECTION
# =====================================

load_dotenv()

api_key = os.getenv("SARVAM_API_KEY")

client = None

if api_key:
    client = SarvamAI(
        api_subscription_key=api_key
    )


# =====================================
# 3. DATA STORAGE
# =====================================

CSV_FILE = "expenses.csv"

def save_expenses():
    df = pd.DataFrame(st.session_state.expenses)
    df.to_csv(CSV_FILE, index=False)


if "expenses" not in st.session_state:

    if os.path.exists(CSV_FILE):
        try:
            old_data = pd.read_csv(CSV_FILE)

            if "Date" not in old_data.columns:
                old_data["Date"] = str(date.today())

            st.session_state.expenses = (
                old_data.to_dict("records")
            )

        except Exception:
            st.session_state.expenses = []

    else:
        st.session_state.expenses = []


if "voice_transcript" not in st.session_state:
    st.session_state.voice_transcript = None

if "detected_expense" not in st.session_state:
    st.session_state.detected_expense = None

if "ai_suggestions" not in st.session_state:
    st.session_state.ai_suggestions = None


# =====================================
# 4. APP HEADER
# =====================================

st.title("💰 SpendSmart AI")

st.subheader(
    "Your Personal AI Expense & Savings Assistant"
)

st.write(
    "Track your daily expenses, analyze spending "
    "and get smart money-saving suggestions."
)

st.divider()


# =====================================
# 5. MANUAL EXPENSE ENTRY
# =====================================

st.header("➕ Add Your Expense")

with st.form("expense_form"):

    amount = st.text_input(
        "Enter amount (₹)",
        placeholder="Example: 250"
    )

    category = st.selectbox(
        "Select category",
        [
            "Food",
            "Travel",
            "Shopping",
            "Education",
            "Other"
        ]
    )

    description = st.text_input(
        "Expense description",
        placeholder="Example: Lunch"
    )

    expense_date = st.date_input(
        "Expense Date",
        value=date.today()
    )

    submitted = st.form_submit_button(
        "Add Expense"
    )

    if submitted:

        try:
            amount_value = float(amount)

            if amount_value <= 0:
                st.warning(
                    "Enter an amount greater than zero."
                )

            else:

                new_expense = {
                    "Amount": amount_value,
                    "Category": category,
                    "Description": description,
                    "Date": str(expense_date)
                }

                st.session_state.expenses.append(
                    new_expense
                )

                save_expenses()

                st.session_state.ai_suggestions = None

                st.success(
                    "Expense added successfully! 🎉"
                )

        except ValueError:
            st.error(
                "Please enter a valid amount."
            )


st.divider()


# =====================================
# 6. EXPENSE DASHBOARD
# =====================================

st.header("📊 Your Expense Dashboard")

if st.session_state.expenses:

    df = pd.DataFrame(
        st.session_state.expenses
    )

    df["Amount"] = pd.to_numeric(
        df["Amount"],
        errors="coerce"
    )

    df["Date"] = pd.to_datetime(
        df["Date"],
        errors="coerce"
    )

    df = df.dropna(
        subset=["Amount", "Date"]
    )

    total = df["Amount"].sum()
    count = len(df)
    average = df["Amount"].mean()

    col1, col2, col3 = st.columns(3)

    col1.metric(
        "Total Spending",
        f"₹{total:,.2f}"
    )

    col2.metric(
        "Total Expenses",
        count
    )

    col3.metric(
        "Average Expense",
        f"₹{average:,.2f}"
    )

    # Expense History

    st.subheader("📋 Expense History")

    display_df = df.copy()
    display_df["Date"] = (
        display_df["Date"].dt.strftime("%Y-%m-%d")
    )

    st.dataframe(
        display_df,
        use_container_width=True,
        hide_index=True
    )

    # Category Chart

    st.subheader("📈 Category-wise Spending")

    category_data = (
        df.groupby("Category")["Amount"]
        .sum()
        .sort_values(ascending=False)
    )

    st.bar_chart(category_data)

    # Monthly Analysis

    st.divider()

    st.subheader("📅 Monthly Expense Analysis")

    df["Month"] = df["Date"].dt.strftime(
        "%Y-%m"
    )

    monthly_data = (
        df.groupby("Month")["Amount"]
        .sum()
        .sort_index()
    )

    st.line_chart(monthly_data)

    st.divider()

    # =====================================
    # 7. SARVAM AI SUGGESTIONS
    # =====================================

    st.header("🤖 AI Money-Saving Suggestions")

    if client is None:

        st.warning(
            "Sarvam API key not found. "
            "Please check your .env file."
        )

    else:

        if st.button(
            "Generate AI Suggestions"
        ):

            expense_data = df[
                [
                    "Amount",
                    "Category",
                    "Description",
                    "Date"
                ]
            ].to_string(index=False)

            prompt = f"""
            You are SpendSmart AI, a friendly
            personal finance assistant.

            Analyze these expenses:

            {expense_data}

            Total spending: ₹{total}

            Provide:

            1. Short spending summary.
            2. Highest spending category.
            3. Three practical money-saving tips.
            4. One positive financial habit.

            Use simple English.
            Do not invent financial data.
            """

            with st.spinner(
                "AI is analyzing your expenses..."
            ):

                try:

                    response = client.chat.completions_v2(
                        model="sarvam-105b-conversations",
                        messages=[
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ]
                    )

                    st.session_state.ai_suggestions = (
                        response.choices[0].message.content
                    )

                except Exception as e:

                    st.error(
                        f"AI Error: {e}"
                    )

        if st.session_state.ai_suggestions:

            st.success(
                "Your AI Suggestions are ready!"
            )

            st.markdown(
                st.session_state.ai_suggestions
            )


else:

    st.info(
        "No expenses added yet. "
        "Add your first expense above!"
    )


st.divider()


# =====================================
# 8. TAMIL VOICE EXPENSE ENTRY
# =====================================

st.header("🎤 Tamil Voice Expense Entry")

st.write(
    "Speak your expense in Tamil or English."
)

audio = st.audio_input(
    "Record your expense"
)

if audio is not None:

    if client is None:

        st.error(
            "Sarvam API key not found."
        )

    elif st.button(
        "Convert Voice to Text"
    ):

        with st.spinner(
            "Converting your voice..."
        ):

            try:

                audio.seek(0)

                voice_response = (
                    client.speech_to_text.transcribe(
                        file=audio,
                        model="saaras:v4",
                        mode="transcribe",
                        language_code="ta-IN"
                    )
                )

                st.session_state.voice_transcript = (
                    voice_response.transcript
                )

                st.session_state.detected_expense = None

            except Exception as e:

                st.error(
                    f"Voice conversion failed: {e}"
                )


# =====================================
# 9. AI EXPENSE DETECTION
# =====================================

if st.session_state.voice_transcript:

    st.subheader("📝 Your Spoken Words")

    st.write(
        st.session_state.voice_transcript
    )

    if st.button(
        "🤖 Extract Expense Details"
    ):

        if client is None:

            st.error("Sarvam AI is not connected.")

        else:

            prompt = f"""
            Extract expense information from:

            {st.session_state.voice_transcript}

            Return ONLY valid JSON:

            {{
                "amount": 150,
                "category": "Food",
                "description": "Lunch"
            }}

            Allowed categories:
            Food, Travel, Shopping, Education, Other.

            Amount must be numeric.
            Do not guess missing information.
            """

            with st.spinner(
                "AI is identifying expense details..."
            ):

                try:

                    response = client.chat.completions_v2(
                        model="sarvam-105b-conversations",
                        messages=[
                            {
                                "role": "user",
                                "content": prompt
                            }
                        ]
                    )

                    raw = (
                        response.choices[0].message.content
                    )

                    match = re.search(
                        r"\{.*\}",
                        raw,
                        re.S
                    )

                    if not match:

                        raise ValueError(
                            "AI did not return valid JSON."
                        )

                    details = json.loads(
                        match.group()
                    )

                    amount_value = float(
                        details["amount"]
                    )

                    category_value = details[
                        "category"
                    ]

                    description_value = str(
                        details["description"]
                    )

                    allowed = [
                        "Food",
                        "Travel",
                        "Shopping",
                        "Education",
                        "Other"
                    ]

                    if (
                        amount_value <= 0
                        or category_value not in allowed
                    ):

                        raise ValueError(
                            "Invalid expense details."
                        )

                    st.session_state.detected_expense = {
                        "Amount": amount_value,
                        "Category": category_value,
                        "Description": description_value,
                        "Date": str(date.today())
                    }

                except Exception as e:

                    st.error(
                        f"Expense extraction failed: {e}"
                    )


# =====================================
# 10. CONFIRM VOICE EXPENSE
# =====================================

if st.session_state.detected_expense:

    st.subheader(
        "✅ Detected Expense Details"
    )

    st.json(
        st.session_state.detected_expense
    )

    if st.button(
        "Confirm and Add Expense"
    ):

        st.session_state.expenses.append(
            st.session_state.detected_expense
        )

        save_expenses()

        st.session_state.detected_expense = None
        st.session_state.voice_transcript = None
        st.session_state.ai_suggestions = None

        st.success(
            "Voice expense added successfully! 🎉"
        )

        st.rerun()


# =====================================
# 11. FOOTER
# =====================================

st.divider()

st.caption(
    "💚 SpendSmart AI | Smart Spending, Better Savings"
)

# =====================================
# PROFESSIONAL UI DESIGN
# =====================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(
        135deg,
        #0b1020,
        #151b32,
        #101827
    );
    color: #f8fafc;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 3rem;
    max-width: 1200px;
}

h1 {
    color: #a78bfa !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #e2e8f0 !important;
}

p, label {
    color: #cbd5e1 !important;
}

div[data-testid="stMetric"] {
    background: #1e293b;
    border: 1px solid #475569;
    padding: 22px;
    border-radius: 16px;
}

div[data-testid="stMetricValue"] {
    color: #a78bfa;
    font-weight: 800;
}

.stButton > button,
.stFormSubmitButton > button {
    background: linear-gradient(
        90deg,
        #7c3aed,
        #4f46e5
    );
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: 700;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #6d28d9;
    color: white;
    border: none;
}

input, textarea {
    border-radius: 10px !important;
}

div[data-testid="stDataFrame"] {
    border: 1px solid #475569;
    border-radius: 12px;
}

hr {
    border-color: #334155;
}

</style>
""", unsafe_allow_html=True)
