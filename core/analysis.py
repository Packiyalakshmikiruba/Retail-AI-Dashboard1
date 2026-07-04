import pandas as pd
from .models import Sales
from sklearn.cluster import KMeans
from typing import Dict, Any

def segment_customers(df: pd.DataFrame) -> pd.DataFrame:
    # 1. வாடிக்கையாளர் வாரியாக தரவுகளைத் தொகுத்தல்
    if df.empty or 'customer__name' not in df.columns:
        return pd.DataFrame()

    cust_data = df.groupby('customer__name').agg({'total_price': 'sum', 'quantity': 'sum'})
    
    # 2. குறைந்தது 3 வாடிக்கையாளர்கள் இருந்தால் மட்டுமே கிளஸ்டரிங் செய்தல்
    if len(cust_data) < 3:
        cust_data['segment'] = 'New Customer'
        return cust_data
    
    # 3. KMeans கிளஸ்டரிங் (n_init=10 என்பது எதிர்கால எச்சரிக்கைகளை தவிர்க்க உதவும்)
    kmeans = KMeans(n_clusters=3, n_init=10, random_state=42)
    cust_data['cluster'] = kmeans.fit_predict(cust_data[['total_price', 'quantity']])
    
    # 4. மேப்பிங்
    mapping = {0: 'Low Spender', 1: 'Medium Buyer', 2: 'High Spender'}
    cust_data['segment'] = cust_data['cluster'].map(mapping)
    
    return cust_data

def get_sales_dataframe():
    # Django QuerySet-லிருந்து DataFrame உருவாக்குதல்
    data = Sales.objects.all().values(
        'product__name',
        'customer__name',
        'quantity',
        'product__price',
        'date'
    )
    df = pd.DataFrame(list(data)) # list(data) என்று மாற்றுவது பாதுகாப்பு

    if df.empty:
        return df

    # Data Cleaning
    df['date'] = pd.to_datetime(df['date']) # தேதியை datetime ஆக்குதல்
    df['total_price'] = df['quantity'] * df['product__price']

    return df

def sales_summary(df=None):
    if df is None: df = get_sales_dataframe()
    
    if df.empty:
        return {"total_sales": 0, "total_orders": 0}

    return {
        "total_sales": float(df['total_price'].sum()),
        "total_orders": int(len(df))
    }

def top_products(df=None, limit=5):
    if df is None: df = get_sales_dataframe()
    if df.empty: return {}

    # Top N products
    result = df.groupby('product__name')['quantity'].sum().sort_values(ascending=False).head(limit)
    return result.to_dict()

def revenue_trend(df=None):
    if df is None: df = get_sales_dataframe()
    if df.empty: return {}

    # காலவரிசைப்படி வருமானம் (Resample by Day)
    result = df.groupby(df['date'].dt.date)['total_price'].sum()
    return result.to_dict()