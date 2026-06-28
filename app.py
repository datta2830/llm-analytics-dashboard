import streamlit as st
import plotly.express as px
import pandas as pd
from data_loader import load_data
from llm_engine import ask_llm

st.set_page_config(page_title="LLM Analytics Dashboard", layout="wide")
st.title("🛒 E-Commerce Analytics Dashboard")
st.caption("Powered by Olist Dataset + Groq LLM")

@st.cache_data
def get_data():
    return load_data()

df, reviews = get_data()

# --- Sidebar Filters ---
st.sidebar.header("Filters")
months = sorted(df['year_month'].unique())
selected_months = st.sidebar.multiselect("Select Month(s)", months, default=months[-6:])
df_filtered = df[df['year_month'].isin(selected_months)]

# --- KPI Cards ---
st.subheader("📊 Key Metrics")
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Orders", f"{df_filtered['order_id'].nunique():,}")
col2.metric("Total Revenue", f"R$ {df_filtered['payment_value'].sum():,.0f}")
col3.metric("Avg Order Value", f"R$ {df_filtered['payment_value'].mean():,.1f}")
col4.metric("Avg Delivery Days", f"{df_filtered['delivery_days'].mean():,.1f}")

st.divider()

# --- Chart 1: Monthly Revenue ---
st.subheader("📈 Monthly Revenue")
monthly = df_filtered.groupby('year_month')['payment_value'].sum().reset_index()
fig1 = px.line(monthly, x='year_month', y='payment_value',
               labels={'year_month': 'Month', 'payment_value': 'Revenue (R$)'},
               markers=True)
st.plotly_chart(fig1, width='stretch')

# --- Chart 2: Top 10 Product Categories ---
st.subheader("🏆 Top 10 Product Categories by Revenue")
cat_rev = df_filtered.groupby('product_category_name')['payment_value'].sum()
cat_rev = cat_rev.sort_values(ascending=False).head(10).reset_index()
fig2 = px.bar(cat_rev, x='payment_value', y='product_category_name',
              orientation='h',
              labels={'payment_value': 'Revenue (R$)', 'product_category_name': 'Category'})
fig2.update_layout(yaxis={'categoryorder': 'total ascending'})
st.plotly_chart(fig2, width='stretch')

# --- Chart 3: Payment Method Distribution ---
st.subheader("💳 Payment Methods")
pay = df_filtered['payment_type'].value_counts().reset_index()
pay.columns = ['payment_type', 'count']
fig3 = px.pie(pay, names='payment_type', values='count', hole=0.4)
st.plotly_chart(fig3, width='stretch')

# --- Chart 4: Delivery Days Distribution ---
st.subheader("🚚 Delivery Days Distribution")
fig4 = px.histogram(df_filtered, x='delivery_days', nbins=30,
                    labels={'delivery_days': 'Days to Deliver'})
st.plotly_chart(fig4, width='stretch')

# --- LLM Insights Section ---
st.divider()
st.subheader("🤖 Ask AI About Your Data")
st.caption("Powered by Groq + LLaMA 3.3 70B")

question = st.text_input("Ask a question about the data:",
                          placeholder="e.g. Why did revenue drop in June 2018?")

if question:
    with st.spinner("Analyzing..."):
        answer = ask_llm(question, df_filtered)
    st.success("AI Insight")
    st.write(answer)