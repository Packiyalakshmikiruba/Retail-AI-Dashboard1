import matplotlib.pyplot as plt
from .analysis import top_products, revenue_trend

def plot_top_products():
    data = top_products()

    if not data:
        print("No data")
        return

    data.head(5).plot(kind='bar')
    plt.title("Top Products")
    plt.xlabel("Product")
    plt.ylabel("Quantity")
    plt.show()


def plot_revenue():
    data = revenue_trend()

    if not data:
        print("No data")
        return

    data.plot(kind='line')
    plt.title("Revenue Trend")
    plt.xlabel("Date")
    plt.ylabel("Revenue")
    plt.show()