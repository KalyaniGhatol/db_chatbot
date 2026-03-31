import sqlite3

DB_FILENAME = "app.db"

def get_db():
    conn = sqlite3.connect(DB_FILENAME, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    conn = get_db()
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS data_dictionary (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            table_name TEXT NOT NULL,
            column_name TEXT NOT NULL,
            data_type TEXT NOT NULL,
            length INTEGER,
            numeric_scale INTEGER,
            description TEXT
        )
    ''')
    
    cursor.execute("SELECT COUNT(*) FROM data_dictionary")
    count = cursor.fetchone()[0]
    
    if count == 0:
        sample_data = [
            ('users', 'user_id', 'INTEGER', None, None, 'Unique identifier for the user'),
            ('users', 'username', 'VARCHAR', 50, None, 'The login handle for the user'),
            ('users', 'email', 'VARCHAR', 255, None, 'Email address of the user'),
            ('orders', 'order_id', 'INTEGER', None, None, 'Primary key of the orders table'),
            ('orders', 'order_total', 'DECIMAL', 10, 2, 'Total amount of the order before taxes'),
            ('orders', 'created_at', 'DATETIME', None, None, 'Timestamp when the order was placed'),
            ('products', 'sku', 'VARCHAR', 100, None, 'Stock keeping unit for the item'),
            ('products', 'price', 'DECIMAL', 8, 2, 'Current selling price of the product'),
        ]
        
        cursor.executemany('''
            INSERT INTO data_dictionary (table_name, column_name, data_type, length, numeric_scale, description)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', sample_data)
        
    conn.commit()
    conn.close()

def search_columns(column_name: str):
    conn = get_db()
    cursor = conn.cursor()
    # Search via exact or substring matching
    cursor.execute('''
        SELECT table_name, column_name, data_type, length, numeric_scale, description 
        FROM data_dictionary 
        WHERE column_name LIKE ?
    ''', (f"%{column_name}%",))
    
    rows = cursor.fetchall()
    conn.close()
    
    return [dict(row) for row in rows]
