import streamlit as st
import pandas as pd
import plotly.express as px

# Configure Streamlit page
st.set_page_config(page_title="Payment Methods Survey Dashboard", layout="wide")

st.title("💳 Analytics Dashboard: Payment Method Preferences")
st.write("Interactive dynamic visualization of survey responses regarding payment method habits and satisfaction.")

# Load and clean data (replicating steps locally inside app.py)
@st.cache_data
def load_clean_data():
    file_path = '/content/drive/MyDrive/paymentProcessPrefer/paymentMethodPrefer.csv'
    try:
        df = pd.read_csv(file_path)
    except FileNotFoundError:
        # Fallback dataset mock for preview if executed outside Google Drive environment
        st.warning("Main dataset path not found. Initializing with cached preview dataset.")
        return pd.DataFrame()

    if 'Email Address' in df.columns:
        df = df.drop(columns=['Email Address'])

    column_mapping = {
        'Timestamp': 'timestamp',
        '1. What is your gender? আপনার লিঙ্গ কী?': 'gender',
        '2. What is your current academic level? আপনি বর্তমানে কোন পর্যায়ে পড়াশোনা করছেন?': 'academic_level',
        '3. Which payment method do you use most frequently?আপনি সবচেয়ে বেশি কোন পেমেন্ট পদ্ধতি ব্যবহার করেন?': 'payment_method_freq',
        '4. How often do you use digital payment methods?আপনি কত ঘন ঘন ডিজিটাল পেমেন্ট পদ্ধতি ব্যবহার করেন?': 'usage_frequency',
        '5. What do you mainly use digital payments for? আপনি মূলত কোন কোন কাজে ডিজিটাল পেমেন্ট ব্যবহার করেন?': 'usage_purpose',
        '6. What is your average monthly spending through digital payments?ডিজিটাল পেমেন্টের মাধ্যমে আপনার মাসিক গড় খরচ কত?': 'monthly_spending',
        '7. What is the main reason for choosing your preferred payment method? আপনার পছন্দের পেমেন্ট পদ্ধতি বেছে নেওয়ার প্রধান কারণ কী?': 'preferred_reason',
        '8. How satisfied are you with your preferred payment method?আপনার পছন্দের পেমেন্ট পদ্ধতি নিয়ে আপনি কতটা সন্তুষ্ট?': 'satisfaction_level',
        '9. What is the biggest problem you face when using digital payments? ডিজিটাল পেমেন্ট ব্যবহারের ক্ষেত্রে আপনি সবচেয়ে বড় কোন সমস্যার সম্মুখীন হন?': 'biggest_problem',
        '10. Do you think digital payments will replace cash payments among university students in the future?আপনি কি মনে করেন ভবিষ্যতে বিশ্ববিদ্যালয়ের শিক্ষার্থীদের মধ্যে ডিজিটাল পেমেন্ট নগদ লেনদেনের জায়গা দখল করবে?': 'will_replace_cash'
    }
    df = df.rename(columns=column_mapping)

    def clean_text(val):
        if isinstance(val, str):
            if '(' in val:
                return val.split('(')[0].strip()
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
    
    # Filtering dataset
    filtered_df = df.copy()
    if selected_gender != "All":
        filtered_df = filtered_df[filtered_df['gender'] == selected_gender]
    if selected_academic != "All":
        filtered_df = filtered_df[filtered_df['academic_level'] == selected_academic]
    
    # Visualizations
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("📊 Preferred Payment Method Distribution")
        fig_pay = px.histogram(filtered_df, x='payment_method_freq', color='gender', barmode='group')
        st.plotly_chart(fig_pay, use_container_width=True)
        
    with col2:
        st.subheader("🔮 Will Digital Replace Cash Payments?")
        fig_replace = px.pie(filtered_df, names='will_replace_cash', hole=0.3)
        st.plotly_chart(fig_replace, use_container_width=True)
        
    col3, col4 = st.columns(2)
    
    with col3:
        st.subheader("💰 Average Monthly Spending")
        fig_spend = px.histogram(filtered_df, x='monthly_spending')
        st.plotly_chart(fig_spend, use_container_width=True)
        
    with col4:
        st.subheader("🔥 Satisfaction Matrix vs Usage Frequency")
        fig_sat = px.density_heatmap(filtered_df, x='usage_frequency', y='satisfaction_level', text_auto=True)
        st.plotly_chart(fig_sat, use_container_width=True)
        
    st.subheader("📋 Filtered Data Preview")
    st.dataframe(filtered_df)
else:
    st.info("No data loaded. Verify dataset configuration.")
