import pandas as pd
from sqlalchemy import create_engine
import boto3
import io

def load_data_to_dwh():
    print("⏳ بدء عملية سحب البيانات من الـ Data Lake ومعالجتها...")
    
    # 1. الاتصال بـ MinIO (بحيرة البيانات)
    s3_client = boto3.client(
        's3',
        endpoint_url='http://localhost:9000',
        aws_access_key_id='saudi_lake_admin',
        aws_secret_access_key='LakePassword2026'
    )
    
    bucket_name = 'saudi-market-raw'
    response = s3_client.list_objects_v2(Bucket=bucket_name)
    
    if 'Contents' not in response:
        print("❌ بحيرة البيانات فارغة حالياً!")
        return
        
    # جلب أحدث ملف Parquet تم رفعه للبحيرة
    latest_file = sorted(response['Contents'], key=lambda x: x['LastModified'])[-1]['Key']
    print(f"📦 تم جلب أحدث ملف من البحيرة: {latest_file}")
    
    obj = s3_client.get_object(Bucket=bucket_name, Key=latest_file)
    df = pd.read_parquet(io.BytesIO(obj['Body'].read()))
    
    # 2. خطوة هندسة البيانات والتحويل (Transformation)
    # حساب إجمالي المبيعات بالريال السعودي
    df['total_sales_sar'] = df['price_sar'] * df['quantity']
    
    # 3. الاتصال بمستودع البيانات (PostgreSQL Data Warehouse - Port 5433)
    engine = create_engine('postgresql://dwh_analytics:DwhPassword2026@localhost:5433/saudi_market_dwh')
    
    # 🔥 وضع الـ Append مثبت لضمان تراكم المبيعات وتضاعف الأرقام في الـ Dashboard
    print("🚀 ضخ البيانات الجديدة وتراكمها داخل مستودع البيانات (DWH)...")
    df.to_sql('fact_sales', engine, if_exists='append', index=False)
    print(f"✅ تم التحديث بنجاح! تم صب {len(df)} صف في المستودع بنمط التراكم (Append).")

if __name__ == '__main__':
    load_data_to_dwh()