import pandas as pd
import hashlib
from sqlalchemy import create_engine
from minio import Minio
from io import BytesIO

print("⏳ 1. جاري الاتصال بقاعدة بيانات الكاشير وسحب الفواتير...")

# 1. الاتصال بسيرفر الكاشير على بورت 5431 باستخدام SQLAlchemy
engine = create_engine("postgresql://saudi_admin:SaudiPassword2026@localhost:5431/erp_production")

# سحب كافة البيانات المتوفرة في الكاشير وتحويلها لـ Pandas DataFrame
query = "SELECT * FROM raw_orders;"
df = pd.read_sql_query(query, engine)

print(f"📊 تم سحب {len(df)} صف بنجاح من الكاشير. جاري تطبيق معايير سدايا للأمان...")

# 2. دالة التشفير والتعمية (SHA-256 Hashing) لحماية الخصوصية
def anonymize_text(text):
    if text:
        return hashlib.sha256(str(text).encode('utf-8')).hexdigest()
    return text

# تشفير البيانات الحساسة فوراً قبل خروجها للبحيرة
df['customer_name'] = df['customer_name'].apply(anonymize_text)
df['customer_phone'] = df['customer_phone'].apply(anonymize_text)
df['customer_email'] = df['customer_email'].apply(anonymize_text)

print("🔒 تم تشفير الأسماء، الجوالات، والإيميلات بنجاح طبقاً للمواصفات!")

# 3. تحويل البيانات لصيغة Parquet الذكية والمضغوطة
print("📦 جاري ضغط البيانات وتحويلها لصيغة Parquet...")
parquet_buffer = BytesIO()
df.to_parquet(parquet_buffer, index=False, compression='snappy')
parquet_buffer.seek(0)

# 4. الاتصال ببحيرة البيانات (MinIO Data Lake)
print("🚀 جاري التحقق من بحيرة البيانات (MinIO) ورفع الملف...")
minio_client = Minio(
    "localhost:9000",
    access_key="saudi_lake_admin",
    secret_key="LakePassword2026",
    secure=False
)

bucket_name = "saudi-market-raw"

# 🔥 تأمين الكود: إنشاء البوكت تلقائياً إذا لم يكن موجوداً
if not minio_client.bucket_exists(bucket_name):
    print(f"⚠️ البوكت '{bucket_name}' غير موجود. جاري إنشائه تلقائياً...")
    minio_client.make_bucket(bucket_name)
    print(f"✅ تم إنشاء البوكت '{bucket_name}' بنجاح.")

# رفع ملف الـ Parquet المحدث إلى الـ Bucket
minio_client.put_object(
    bucket_name=bucket_name,
    object_name="orders_data_2026.parquet",
    data=parquet_buffer,
    length=parquet_buffer.getbuffer().nbytes,
    content_type="application/octet-stream"
)

print(f"🏆 مبروك! الملف المحدث متوفر الآن في الـ Data Lake بحجم {len(df)} صف وأمان تام!")