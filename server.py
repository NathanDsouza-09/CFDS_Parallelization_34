import socket
import pandas as pd
import pickle
import sqlite3
from threading import Thread

HOST = '127.0.0.1'
PORT = 65432
CHUNK_SIZE = 100000  # Adjust for memory
DB_NAME = "sales_results.db"
DATA_FILE = "sample_sales_data.csv"

workers = []

def save_to_db(result):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    INSERT INTO partial_results (worker_id, rows_processed, total_sales, min_price, max_price, avg_price)
    VALUES (?, ?, ?, ?, ?, ?)
    """, (
        result['worker_id'],
        result['rows_processed'],
        result['total_sales'],
        result['min_price'],
        result['max_price'],
        result['avg_price']
    ))
    conn.commit()
    conn.close()
    print(f"Saved results from {result['worker_id']}")

def handle_worker(conn, addr):
    print(f"Worker connected: {addr}")
    try:
        while True:
            data = conn.recv(4096)
            if not data:
                break
            result = pickle.loads(data)
            save_to_db(result)
    except Exception as e:
        print(f"Error with {addr}: {e}")
    conn.close()
    print(f"Connection closed: {addr}")

def aggregate_results():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
    SELECT SUM(rows_processed), SUM(total_sales), MIN(min_price), MAX(max_price), AVG(avg_price)
    FROM partial_results
    """)
    final = cursor.fetchone()
    conn.close()
    print("\n=== FINAL AGGREGATED RESULTS ===")
    print(f"Total Rows Processed: {final[0]}")
    print(f"Total Sales Amount: {final[1]:.2f}")
    print(f"Min Price: {final[2]:.2f}")
    print(f"Max Price: {final[3]:.2f}")
    print(f"Average Price: {final[4]:.2f}")

def send_chunks_to_workers(df):
    total_chunks = (len(df) // CHUNK_SIZE) + 1
    print(f"Total chunks: {total_chunks}")
    for i in range(total_chunks):
        chunk = df.iloc[i*CHUNK_SIZE:(i+1)*CHUNK_SIZE]
        serialized_chunk = pickle.dumps(chunk)
        if i < len(workers):
            workers[i].sendall(serialized_chunk)
        else:
            print("Not enough workers for all chunks.")

def main():
    print("Loading dataset...")
    df = pd.read_csv(DATA_FILE)
    print(f"Dataset loaded: {len(df)} rows")

    server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server.bind((HOST, PORT))
    server.listen()
    print(f"Server listening on {HOST}:{PORT}")

    while len(workers) < 2:
        conn, addr = server.accept()
        workers.append(conn)
        thread = Thread(target=handle_worker, args=(conn, addr))
        thread.start()

    send_chunks_to_workers(df)

    input("\nPress Enter to aggregate results...")
    aggregate_results()

if __name__ == "__main__":
    main()
    