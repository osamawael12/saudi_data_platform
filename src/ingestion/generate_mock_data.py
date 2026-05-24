import psycopg2
import random
from datetime import datetime, timedelta
from faker import Faker
from psycopg2.extras import execute_batch

# تهيئة مكتبة Faker لتوليد بيانات واقعية
fake = Faker(['en_US'])

# 1. الاتصال الذكي بقاعدة بيانات الكاشير (ERP) على البورت 5431
try:
    print("🔄 محاولة الاتصال بسيرفر الكاشير عبر بورت 5431...")
    conn = psycopg2.connect(
        host="localhost",
        port="5431",
        user="saudi_admin",
        password="SaudiPassword2026",
        database="erp_production"
    )
except Exception as e:
    print(f"⚠️ المحاولة الأولى فشلت بسبب: {e}")
    print("🔄 محاولة الاتصال باليوزر الافتراضي postgres كخطة بديلة...")
    conn = psycopg2.connect(
        host="localhost",
        port="5431",
        user="postgres",
        password="SaudiPassword2026",
        database="erp_production"
    )

cursor = conn.cursor()

# 2. إنشاء الجدول إذا لم يكن موجوداً (تم إزالة DROP TABLE لضمان تراكم البيانات)
cursor.execute("""
    CREATE TABLE IF NOT EXISTS raw_orders (
        order_id SERIAL PRIMARY KEY,
        customer_id INT,
        customer_name VARCHAR(100),
        customer_phone VARCHAR(50),
        customer_email VARCHAR(100),
        product_name_ar VARCHAR(100),
        category VARCHAR(50),
        price_sar DECIMAL(10, 2),
        quantity INT,
        branch_city VARCHAR(50),
        payment_method VARCHAR(30),
        order_date TIMESTAMP
    );
""")
conn.commit()

# 3. قائمة المنتجات والبيانات الثابتة
products = [
    ("تمر سكري ملكي فاخر 1 كجم", "التمور", 85.00),
    ("تمر خلاص الأحساء ممتاز", "التمور", 45.00),
    ("عجوة المدينة المنورة علبة دائرية", "التمور", 120.00),
    ("قهوة عربية شقراء بالهيل والزعفران", "المشروبات", 55.00),
    ("هيل هندي نخب أول 250 جرام", "البهارات", 40.00),
    ("زعفران نقيل إيراني أصلي 5 جرام", "البهارات", 150.00),
    ("سمن غنم بري جنوبي", "المنتجات المحلية", 95.00),
    ("خلاصة تمر (دبس) طبيعي 500 مل", "التحلية", 25.00),
    ("طحينة سمسم فاخرة للتمور", "التحلية", 18.00),
    ("شاي مخدر تلقيمة جودة عالية", "المشروبات", 30.00)
]

cities = ["الرياض", "جدة", "الدمام", "مكة المكرمة", "المدينة المنورة", "خميس مشيط", "بريدة"]
payments = ["مدى (Mada)", "Visa/Mastercard", "Apple Pay", "نقداً (Cash)"]

# إنشاء قائمة ثابتة بـ 500 عميل حقيقيين
print("⏳ جاري تجهيز قاعدة بيانات العملاء الواقعية...")
customer_pool = []
for _ in range(500):
    cust_id = random.randint(10001, 15000)
    name = fake.name()
    phone = f"05{random.randint(3, 9)}{random.randint(1000000, 9999999)}"
    email = f"{name.lower().replace(' ', '_')}@saudi-mail.com"
    customer_pool.append((cust_id, name, phone, email))

print("⏳ جاري ضخ 10,000 فاتورة جديدة وتراكمية في نظام الـ ERP...")

# 4. توليد 10,000 فاتورة ممتدة من 2025 حتى 2026
start_date = datetime(2025, 1, 1)
bulk_data = []

for i in range(10000):
    cust = random.choice(customer_pool)
    prod = random.choice(products)
    qty = random.choices([1, 2, 3, 4, 5], weights=[60, 25, 10, 3, 2])[0]
    city = random.choices(cities, weights=[40, 25, 15, 8, 6, 3, 3])[0]
    pay = random.choices(payments, weights=[50, 20, 25, 5])[0]
    o_date = start_date + timedelta(days=random.randint(0, 500), hours=random.randint(0, 23), minutes=random.randint(0, 59))
    
    bulk_data.append((
        cust[0], cust[1], cust[2], cust[3],
        prod[0], prod[1], prod[2], qty,
        city, pay, o_date
    ))

insert_query = """
    INSERT INTO raw_orders (customer_id, customer_name, customer_phone, customer_email, product_name_ar, category, price_sar, quantity, branch_city, payment_method, order_date)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
"""
execute_batch(cursor, insert_query, bulk_data)

conn.commit()
cursor.close()
conn.close()
print("✅ نجاح باهر! تم حقن وإضافة 10,000 فاتورة جديدة بنجاح في طبقة الكاشير!")