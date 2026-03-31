import os
import pandas as pd
import json

base_path = r"C:\Users\ghato\db_chatbot"
filename1 = "1s_dbexcel.xlsx"
filename2 = "1s_dbexcel.xlsx.xlsx"

# Try to find exactly which file exists
target_file = None
if os.path.exists(os.path.join(base_path, filename1)):
    target_file = os.path.join(base_path, filename1)
elif os.path.exists(os.path.join(base_path, filename2)):
    target_file = os.path.join(base_path, filename2)
    # We will rename it to what you expect behind the scenes
    os.rename(target_file, os.path.join(base_path, filename1))
    target_file = os.path.join(base_path, filename1)

if not target_file:
    print("Could not find the Excel file!")
else:
    print(f"Successfully located file at {target_file}")
    try:
        df = pd.read_excel(target_file, nrows=1)
        print("COLUMNS_FOUND:", list(df.columns))
    except Exception as e:
        print(f"Failed to read the excel file. Error: {e}")
