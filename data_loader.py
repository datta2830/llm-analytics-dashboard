import pandas as pd
import os

def load_data():
    base = "data/"

    orders = pd.read_csv(base + "olist_orders_dataset.csv")
    order_items = pd.read_csv(base + "olist_order_items_dataset.csv")
    customers = pd.read_csv(base + "olist_customers_dataset.csv")
    payments = pd.read_csv(base + "olist_order_payments_dataset.csv")
    products = pd.read_csv(base + "olist_products_dataset.csv")
    reviews = pd.read_csv(base + "olist_order_reviews_dataset.csv")

    # Convert date columns
    date_cols = ['order_purchase_timestamp', 'order_delivered_customer_date',
                 'order_estimated_delivery_date']
    for col in date_cols:
        orders[col] = pd.to_datetime(orders[col])

    # Merge everything into one master dataframe
    df = orders.merge(order_items, on='order_id', how='left')
    df = df.merge(customers, on='customer_id', how='left')
    df = df.merge(payments, on='order_id', how='left')
    df = df.merge(products, on='product_id', how='left')

    # Keep only delivered orders
    df = df[df['order_status'] == 'delivered'].copy()

    # Add useful columns
    df['year_month'] = df['order_purchase_timestamp'].dt.to_period('M').astype(str)
    df['delivery_days'] = (
        df['order_delivered_customer_date'] - df['order_purchase_timestamp']
    ).dt.days

    return df, reviews

if __name__ == "__main__":
    df, reviews = load_data()
    print("Shape:", df.shape)
    print(df.head(2))