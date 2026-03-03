import sqlite3
import pandas as pd

csv_file = "fifa.csv"  # Dosya adını kendi dosyanla değiştir
df = pd.read_csv(csv_file)
conn = sqlite3.connect("fifa.db") # Aynı dosya adını .db uzantılı şekilde yaz

df.to_sql("football", conn, if_exists="replace", index=False) #tablo_adi kısmı değiştirilebilir

conn.close()
