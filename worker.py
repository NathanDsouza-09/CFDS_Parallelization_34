import socket
import pickle
import pandas as pd
import uuid

HOST = '127.0.0.1'
PORT = 65432

worker_id = str(uuid.uuid4())

def main():
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.connect((HOST, PORT))
    print(f"Connected to server as {worker_id}")

    data = b""
    while True:
        part = s.recv(4096)
        if not part:
            break
        data += part

    if data:
        df_chunk = pickle.loads(data)
        print(f"Received chunk with {len(df_chunk)} rows")

        rows = len(df_chunk)
        total_sales = (df_chunk['Price'] * df_chunk['Quantity']).sum()
        min_price = df_chunk['Price'].min()
        max_price = df_chunk['Price'].max()
        avg_price = df_chunk['Price'].mean()

        result = {
            "worker_id": worker_id,
            "rows_processed": rows,
            "total_sales": total_sales,
            "min_price": min_price,
            "max_price": max_price,
            "avg_price": avg_price
        }

        s.sendall(pickle.dumps(result))
        print("Partial results sent to server")

    s.close()

if __name__ == "__main__":
    main()