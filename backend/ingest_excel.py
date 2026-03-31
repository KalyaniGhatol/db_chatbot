import pandas as pd
import sqlite3
import os

DB_FILENAME = "app.db"
EXCEL_FILE = r"C:\Users\ghato\db_chatbot\1s_dbexcel.xlsx"

def ingest():
    if not os.path.exists(EXCEL_FILE):
        print(f"Cannot find {EXCEL_FILE}")
        return

    print("Loading all sheets from Excel file...")
    # sheet_name=None forces pandas to load all sheets as a dictionary of DataFrames
    all_sheets = pd.read_excel(EXCEL_FILE, sheet_name=None)
    
    conn = sqlite3.connect(DB_FILENAME)
    cursor = conn.cursor()

    print("Clearing old data_dictionary...")
    cursor.execute("DELETE FROM data_dictionary")

    total_records = 0

    for sheet_name, df in all_sheets.items():
        print(f"Processing sheet/database: {sheet_name} ({len(df)} records)")
        
        # Normalize column names to lowercase manually for consistency
        df.columns = [str(col).strip().lower() for col in df.columns]
        
        # Use the name of the Excel sheet directly as our table_name/database identifier!
        df['table_name'] = str(sheet_name).strip()
            
        # Fill NaN with None
        df = df.where(pd.notnull(df), None)
        records = df.to_dict('records')
        cols = df.columns.tolist()

        placeholders = ", ".join(["?"] * len(cols))
        query = f"INSERT INTO data_dictionary ({', '.join(cols)}) VALUES ({placeholders})"
        
        try:
            tuples = [tuple(rec.get(col) for col in cols) for rec in records]
            cursor.executemany(query, tuples)
            total_records += len(records)
        except Exception as e:
            print(f"Error during ingestion of sheet {sheet_name}: {e}")

    # Commit all sheets to SQLite
    conn.commit()
    conn.close()
    
    print(f"Successfully ingested {total_records} TOTAL records across {len(all_sheets.keys())} databases/sheets!")

if __name__ == "__main__":
    ingest()
