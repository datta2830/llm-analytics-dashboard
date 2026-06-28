import os
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

client = Groq(api_key=os.getenv("GROQ_API_KEY"))

def build_data_summary(df):
    summary = f"""
Dataset Summary:
- Total Orders: {df['order_id'].nunique():,}
- Total Revenue: R$ {df['payment_value'].sum():,.0f}
- Avg Order Value: R$ {df['payment_value'].mean():,.1f}
- Avg Delivery Days: {df['delivery_days'].mean():,.1f}
- Date Range: {df['year_month'].min()} to {df['year_month'].max()}

Monthly Revenue (last 6 months):
{df.groupby('year_month')['payment_value'].sum().tail(6).to_string()}

Top 5 Product Categories by Revenue:
{df.groupby('product_category_name')['payment_value'].sum().sort_values(ascending=False).head(5).to_string()}

Payment Methods:
{df['payment_type'].value_counts().to_string()}
"""
    return summary

def ask_llm(question, df):
    summary = build_data_summary(df)
    
    prompt = f"""
You are a senior data analyst. Analyze the following e-commerce dataset summary and answer the question clearly and concisely.

Dataset Summary:
{summary}

Question: {question}

Provide a structured insight with:
1. Direct answer
2. Key observation from the data
3. One actionable recommendation
"""
    
    response = client.chat.completions.create(
        model="llama-3.3-70b-versatile",
        messages=[{"role": "user", "content": prompt}],
        max_tokens=500
    )
    
    return response.choices[0].message.content