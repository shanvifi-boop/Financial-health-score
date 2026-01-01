from supabase import create_client
import os
import streamlit as st
import pandas as pd
from datetime import datetime
from logic.score_engine import calculate_health_score
import plotly.express as px

# ----------------- Supabase setup -----------------
SUPABASE_URL = os.getenv(
    "SUPABASE_URL", "https://uwjhkwznrjguvuzjilgb.supabase.co"
)
SUPABASE_KEY = os.getenv(
    "SUPABASE_ANON_KEY", "sb_publishable_EfSARNos5onOwitJlWlDYA_wBej1Z6y"
)
supabase = create_client(SUPABASE_URL, SUPABASE_KEY)

# ----------------- Streamlit page config -----------------
st.set_page_config(page_title="Financial Health Score", page_icon="📊")
st.title("💰 Financial Health Score")

# ----------------- Session state -----------------
if "user" not in st.session_state:
    st.session_state.user = None
if "edit_row" not in st.session_state:
    st.session_state.edit_row = None

# ----------------- Login simulation -----------------
st.subheader("Login to access the calculator")
email = st.text_input("Enter your email")

if st.button("Send Magic Link"):
    if email:
        st.info(
            f"A magic login link has been 'sent' to {email}. For local testing, tick the checkbox below to simulate login."
        )

if st.session_state.user is None and st.checkbox("I am logged in via magic link"):
    st.session_state.user = {"email": email}

# ----------------- Logged in content -----------------
if st.session_state.user:
    st.success(f"Logged in as {st.session_state.user['email']}")
    st.write("Enter your financial details below:")

    # ----------------- Layout: Inputs and Results -----------------
    col_inputs, col_results = st.columns([1, 1])

    with col_inputs:
        st.header("📥 Inputs")

        if st.session_state.edit_row:
            row = st.session_state.edit_row
            income = st.number_input("Monthly Income (₹)", min_value=0, value=row["income"])
            total_emi = st.number_input("Total Monthly EMI (₹)", min_value=0, value=row["total_emi"])
            emergency_months = st.slider("Emergency Fund (months)", 0, 12, value=row["emergency_months"])
            savings = st.number_input("Monthly Savings (₹)", min_value=0, value=row["savings"])
            health_insurance = st.checkbox("Health Insurance?", value=row["health_insurance"])
            life_insurance = st.checkbox("Life Insurance?", value=row["life_insurance"])
            income_growth = st.slider("Annual Income Growth (%)", 0, 20, value=row["income_growth"])
            skill_added = st.checkbox("Added new skills?", value=row["skill_added"])
            years_since_promotion = st.slider("Years since last promotion", 0, 10, value=row["years_since_promotion"])
            submit_label = "Update Score"
        else:
            income = st.number_input("Monthly Income (₹)", min_value=0)
            total_emi = st.number_input("Total Monthly EMI (₹)", min_value=0)
            emergency_months = st.slider("Emergency Fund (months)", 0, 12, 3)
            savings = st.number_input("Monthly Savings (₹)", min_value=0)
            health_insurance = st.checkbox("Health Insurance?")
            life_insurance = st.checkbox("Life Insurance?")
            income_growth = st.slider("Annual Income Growth (%)", 0, 20, 5)
            skill_added = st.checkbox("Added new skills?")
            years_since_promotion = st.slider("Years since last promotion", 0, 10, 2)
            submit_label = "Calculate Health Score"

    with col_results:
        st.header("📊 Result")
        result_placeholder = st.empty()

    # ----------------- Calculate / Update Health Score -----------------
    if st.button(submit_label):
        data = {
            "income": income,
            "total_emi": total_emi,
            "emergency_months": emergency_months,
            "savings": savings,
            "health_insurance": health_insurance,
            "life_insurance": life_insurance,
            "income_growth": income_growth,
            "skill_added": skill_added,
            "years_since_promotion": years_since_promotion,
        }

        result = calculate_health_score(data)
        score = result.get("score", 0)
        category = result.get("category", "Critical")
        created_at = datetime.now().isoformat()

        try:
            if st.session_state.edit_row:
                supabase.table("user_scores").update(
                    {"score": score, "category": category, **data, "created_at": created_at}
                ).eq("id", st.session_state.edit_row["id"]).execute()
                st.success("Score updated successfully!")
                st.session_state.edit_row = None
            else:
                supabase.table("user_scores").insert(
                    {"email": st.session_state.user["email"], "score": score,
                     "category": category, **data, "created_at": created_at}
                ).execute()
                st.success("Score saved to Supabase!")
        except Exception as e:
            st.error(f"Failed to save/update score: {e}")

        # ----------------- Show result -----------------
        category_colors = {"Excellent": "green", "Good": "blue", "Average": "orange", "Critical": "red"}
        color = category_colors.get(category, "gray")

        with col_results:
            st.metric("Overall Score", score)
            st.markdown(
                f"""
                <div style="padding:12px; border-radius:8px;
                background-color:{color}20; color:{color};
                font-size:18px;font-weight:600;">
                Category: {category}
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.subheader("🔍 Score Breakdown")
            breakdown = result.get("breakdown", {
                "Income": income,
                "Savings": savings,
                "EMI": total_emi,
                "Emergency Fund": emergency_months * savings,
            })
            if isinstance(breakdown, dict):
                breakdown_df = pd.DataFrame({"Score": breakdown.values()}, index=breakdown.keys())
            else:
                breakdown_df = breakdown
            st.bar_chart(breakdown_df)

    # ----------------- Collapsible Score History & Trend -----------------
    with st.expander("📋 View Your Score History and Trend"):
        try:
            history = supabase.table("user_scores").select("*").eq(
                "email", st.session_state.user["email"]
            ).order("created_at", desc=True).execute()

            if history.data:
                df_history = pd.DataFrame(history.data)
                df_history_display = df_history[
                    ["id", "score", "category", "income", "total_emi", "savings", "created_at"]
                ]

                # ----------------- Download CSV button -----------------
                csv = df_history_display.to_csv(index=False).encode("utf-8")
                st.download_button(
                    label="⬇️ Download Score History CSV",
                    data=csv,
                    file_name="score_history.csv",
                    mime="text/csv"
                )

                st.write("Edit or Delete past scores:")
                for idx, row in df_history_display.iterrows():
                    col1, col2, col3, col4 = st.columns([2, 2, 1, 1])
                    col1.write(f"{row['created_at'].strftime('%Y-%m-%d %H:%M')}")
                    col2.write(f"Score: {row['score']} | Category: {row['category']}")
                    if col3.button("Edit", key=f"edit_{row['id']}"):
                        st.session_state.edit_row = row
                        st.experimental_rerun()
                    if col4.button("Delete", key=f"del_{row['id']}"):
                        supabase.table("user_scores").delete().eq("id", row['id']).execute()
                        st.experimental_rerun()

                # Trend chart
                st.subheader("📈 Score Trend Over Time")
                trend_df = df_history_display.sort_values("created_at")
                trend_df["category_color"] = trend_df["category"].map({
                    "Excellent": "green", "Good": "blue", "Average": "orange", "Critical": "red"
                })
                fig = px.scatter(
                    trend_df,
                    x="created_at",
                    y="score",
                    color="category",
                    color_discrete_map={
                        "Excellent": "green", "Good": "blue", "Average": "orange", "Critical": "red"
                    },
                    size_max=15,
                    labels={"created_at": "Date", "score": "Score"},
                )
                fig.update_traces(mode="lines+markers", line=dict(width=3))
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("No previous scores found.")
        except Exception as e:
            st.error(f"Failed to fetch history: {e}")

else:
    st.info("Please login using your email to access the calculator.")
