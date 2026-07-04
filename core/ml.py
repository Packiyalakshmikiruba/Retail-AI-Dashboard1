import pandas as pd
from .models import Sales
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import LabelEncoder
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LinearRegression
from sklearn.cluster import KMeans
from .analysis import get_sales_dataframe

def get_ml_data():
    data = Sales.objects.all().values(
        'quantity',
        'product__price'
    )

    df = pd.DataFrame(data)

    if df.empty:
        return df

    df['total_price'] = df['quantity'] * df['product__price']

    return df

def train_model():
    df = get_sales_dataframe()
    if df is None or df.empty or len(df) < 20: # தரவுகளை அதிகரிப்போம்
        return {"model_accuracy": 0.0, "total_records": len(df) if df is not None else 0}

    # தேதியிலிருந்து அம்சங்களை எடுப்பது (Assuming 'date' column exists)
    df['date'] = pd.to_datetime(df['date'])
    df['month'] = df['date'].dt.month
    df['day_of_week'] = df['date'].dt.dayofweek

    # Encoding
    le_prod = LabelEncoder()
    df["product_encoded"] = le_prod.fit_transform(df["product__name"])
    
    # Target: சராசரிக்கு மேல் விற்பனை
    avg = df["total_price"].mean()
    df["high_sale"] = (df["total_price"] > avg).astype(int)

    # Features: இப்போது இன்னும் அதிக தரவுகள் உள்ளன
    X = df[["product_encoded", "quantity", "month", "day_of_week"]]
    y = df["high_sale"]

    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)
    
    # RandomForest மேம்படுத்தப்பட்ட மாடல்
    model = RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42)
    model.fit(X_train, y_train)

    accuracy = model.score(X_test, y_test)

    return {
        "model_accuracy": round(float(accuracy) * 100, 2),
        "total_records": len(df),
        "message": "Model upgraded with Random Forest!"
    }