import streamlit as st
import pandas as pd
import plotly.express as px

# Configure the Streamlit page
st.set_page_config(page_title="Payment Methods Survey Dashboard", layout="wide")

st.title("💳 Analytics Dashboard: Payment Method Preferences")
st.write("Interactive dynamic visualization of university student survey responses regarding payment method habits, satisfaction, and preferences.")

# Load and clean data (configured for deployment and local testing)
@st.cache_data
def load_clean_data():
    # Target path locally or fallback to Drive
    file_path = 'PaymentMethodPrefer.csv'
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        try:
            df = pd.read_csv('/content/drive/MyDrive/PaymentMethodPreference.csv')
        except FileNotFoundError:
            st.error("Dataset file not found! Please place 'PaymentMethodPrefer.csv' in the same directory as this script, or verify your Google Drive connection.")
            return pd.DataFrame()

    # Dynamically drop email columns
    email_cols = [col for col in df.columns if 'email' in col.lower()]
    if email_cols:
        df = df.drop(columns=email_cols)

    # Map 11 columns to clean standard names
    column_mapping = {
        'Timestamp': 'timestamp',
        'Gender': 'gender',
        'Academics': 'academic_level',
        'Payment ': 'payment_method_freq',
        'Frequency': 'usage_frequency',
        'Motive': 'usage_purpose',
        'Spending': 'monthly_spending',
        'Reason': 'preferred_reason',
        'Experience': 'satisfaction_level',
        'Problem': 'biggest_problem',
        'Thoughts': 'will_replace_cash'
    }
    df = df.rename(columns=column_mapping)

    # Extract clean English values by removing Bengali translation parts
    def clean_text(val):
        if isinstance(val, str):
            if '(' in val:
                return val.split('(')[0].strip()
            if '।' in val:
                return val.split('।')[0].strip()
        return val

    columns_to_clean = ['gender', 'academic_level', 'usage_frequency', 'monthly_spending', 'preferred_reason', 'satisfaction_level', 'will_replace_cash']
    for col in columns_to_clean:
        if col in df.columns:
            df[col] = df[col].apply(clean_text)
    return df

df = load_clean_data()

if not df.empty:
    # Sidebar Interactive Filters
    st.sidebar.header("Dashboard Filters")

    gender_list = ["All"] + list(df['gender'].dropna().unique())
    selected_gender = st.sidebar.selectbox("Filter by Gender", gender_list)

    academic_list = ["All"] + list(df['academic_level'].dropna().unique())
    selected_academic = st.sidebar.selectbox("Filter by Academic Level", academic_list)

    # Filter dataset based on selections
    filtered_df = df.copy()
    if selected_gender != "All":
        filtered_df = filtered_df[filtered_df['gender'] == selected_gender]
    if selected_academic != "All":
        filtered_df = filtered_df[filtered_df['academic_level'] == selected_academic]

    # Render metrics cards
    kpi1, kpi2 = st.columns(2)
    kpi1.metric("Total Survey Responses", len(df))
    kpi2.metric("Responses (Filtered)", len(filtered_df))

    st.markdown("---")

    # Grid layout of plots
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("📊 Payment Methods Used")
        fig_pay = px.histogram(filtered_df, x='payment_method_freq', color='gender', barmode='group')
        st.plotly_chart(fig_pay, use_container_width=True)

    with col2:
        st.subheader("🔮 Will Digital Replace Cash in Future?")
        fig_replace = px.pie(filtered_df, names='will_replace_cash', hole=0.3)
        st.plotly_chart(fig_replace, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        st.subheader("💰 Average Monthly Spending")
        fig_spend = px.histogram(filtered_df, x='monthly_spending', color_discrete_sequence=['#2ECC71'])
        st.plotly_chart(fig_spend, use_container_width=True)

    with col4:
        st.subheader("🔥 Satisfaction vs Usage Frequency")
        fig_sat = px.density_heatmap(filtered_df, x='usage_frequency', y='satisfaction_level', text_auto=True)
        st.plotly_chart(fig_sat, use_container_width=True)

    st.subheader("📋 Filtered Data Table Preview")
    st.dataframe(filtered_df)
else:
    st.info("Awaiting data load...")
