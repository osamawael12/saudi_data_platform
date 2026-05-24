import psycopg2
import pandas as pd

# الاتصال بمستودع البيانات (DWH) على بورت 5433
conn = psycopg2.connect(
    host="localhost", port="5433",
    user="dwh_analytics", password="DwhPassword2026", database="saudi_market_dwh"
)

# قراءة أول 5 صفوف من جدول الحقائق النهائي
query = "SELECT * FROM fact_sales LIMIT 5;"
df = pd.read_sql_query(query, conn)
conn.close()

# عرض البيانات في الترمينال
print("📊 معاينة أول 5 فواتير جوة مستودع البيانات الـ DWH:")
print(df.to_string())