import pandas as pd
import numpy as np
import random
from datetime import datetime, timedelta

NUM_ROWS = 100000  

# Generate transaction IDs
transaction_ids = [f"T{str(i).zfill(7)}" for i in range(1, NUM_ROWS + 1)]

# Random product names
products = [f"Product_{random.randint(1, 1000)}" for _ in range(NUM_ROWS)]

# Random dates in last 2 years
start_date = datetime.now() - timedelta(days=730)
dates = [start_date + timedelta(days=random.randint(0, 730)) for _ in range(NUM_ROWS)]

# Prices and quantities
prices = np.round(np.random.uniform(5, 500, size=NUM_ROWS), 2)
quantities = np.random.randint(1, 20, size=NUM_ROWS)

# Create DataFrame
df = pd.DataFrame({
    "TransactionID": transaction_ids,
    "Product": products,
    "Date": dates,
    "Price": prices,
    "Quantity": quantities
})

# Save CSV
df.to_csv("sample_sales_data.csv", index=False)
print("CSV file 'sample_sales_data.csv' generated successfully!")