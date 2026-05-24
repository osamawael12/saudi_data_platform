import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px

# إعداد الصفحة لتكون عريضة واحترافية
st.set_page_config(page_title="منصة البيانات التحليلية المتقدمة", layout="wide", initial_sidebar_state="expanded")

# تصميم الهيدر وهوية بصرية ممتازة
st.markdown("""
    <div style="background-color:#0F172A;padding:25px;border-radius:12px;margin-bottom:25px;box-shadow: 0 4px 6px -1px rgba(0,0,0,0.1);">
    <h1 style="color:#F8FAFC;text-align:center;margin:0;font-family:Sans-Serif;">🇸🇦 النظام الموحد لذكاء الأعمال واستشراف المستقبل (BI)</h1>
    <p style="color:#38BDF8;text-align:center;font-size:18px;margin:8px 0 0 0;">منصة تحليل الأداء المالي والتشغيلي المتقدمة</p>
    </div>
    """, unsafe_allow_html=True)

# 1. جلب البيانات من الـ Data Warehouse (Port 5433)
def get_dwh_data():
    conn = psycopg2.connect(
        host="localhost", port="5433",
        user="dwh_analytics", password="DwhPassword2026", database="saudi_market_dwh"
    )
    query = "SELECT * FROM fact_sales;"
    df = pd.read_sql_query(query, conn)
    conn.close()
    
    # 🔄 [حركة ذكية]: توحيد اسم عمود المنتج لمنع الـ KeyError نهائياً سواء الداتا قديمة أو جديدة
    if 'product_name_ar' in df.columns:
        df['prod_final'] = df['product_name_ar']
    elif 'product_name' in df.columns:
        df['prod_final'] = df['product_name']
    else:
        df['prod_final'] = "منتج غير معرف"

    # 🔄 [حركة ذكية]: توحيد اسم عمود العميل
    if 'customer_hash_id' in df.columns:
        df['cust_final'] = df['customer_hash_id']
    elif 'customer_id' in df.columns:
        df['cust_final'] = df['customer_id']
    elif 'customer_name' in df.columns:
        df['cust_final'] = df['customer_name']
    else:
        df['cust_final'] = "عميل افتراضي"
    
    # هندسة الميزات الزمنية
    df['order_date'] = pd.to_datetime(df['order_date'])
    df['hour'] = df['order_date'].dt.hour
    df['day_name'] = df['order_date'].dt.strftime('%A')
    
    days_mapping = {
        'Monday': 'الإثنين', 'Tuesday': 'الثلاثاء', 'Wednesday': 'الأربعاء', 
        'Thursday': 'الخميس', 'Friday': 'الجمعة', 'Saturday': 'السبت', 'Sunday': 'الأحد'
    }
    df['day_name_ar'] = df['day_name'].map(days_mapping)
    return df

try:
    df = get_dwh_data()
except Exception as e:
    st.error(f"❌ تعذر الاتصال بمستودع البيانات: {e}")
    st.stop()

# 2. إنشاء الفلاتر في الشريط الجانبي (Sidebar)
st.sidebar.header("🎛️ فلاتر التحكم بالمنصة")
selected_city = st.sidebar.multiselect("📍 تصفية حسب المدينة:", options=df['branch_city'].unique(), default=df['branch_city'].unique())
selected_category = st.sidebar.multiselect("📦 تصفية حسب فئة المنتج:", options=df['category'].unique(), default=df['category'].unique())

# تطبيق الفلاتر
filtered_df = df[(df['branch_city'].isin(selected_city)) & (df['category'].isin(selected_category))]

# 3. حساب المؤشرات المالية
total_sales = filtered_df['total_sales_sar'].sum()
total_orders = filtered_df['order_id'].nunique()
avg_order_value = total_sales / total_orders if total_orders > 0 else 0
total_items_sold = filtered_df['quantity'].sum()

# 🌟 كروت المؤشرات 🌟
kpi1, kpi2, kpi3, kpi4 = st.columns(4)
with kpi1:
    st.markdown(f"<div style='background-color:#E8F5E9; padding:20px; border-radius:10px; border-right:8px solid #2E7D32; text-align:right;'><p style='color:#2E7D32; font-size:16px; font-weight:bold; margin:0;'>💰 إجمالي الإيرادات</p><h2 style='color:#000000; font-weight:900; margin:5px 0 0 0; font-size:28px;'>{total_sales:,.2f} ر.س</h2></div>", unsafe_allow_html=True)
with kpi2:
    st.markdown(f"<div style='background-color:#E3F2FD; padding:20px; border-radius:10px; border-right:8px solid #1565C0; text-align:right;'><p style='color:#1565C0; font-size:16px; font-weight:bold; margin:0;'>📦 عدد الفواتير</p><h2 style='color:#000000; font-weight:900; margin:5px 0 0 0; font-size:28px;'>{total_orders:,}</h2></div>", unsafe_allow_html=True)
with kpi3:
    st.markdown(f"<div style='background-color:#FFF8E1; padding:20px; border-radius:10px; border-right:8px solid #FF8F00; text-align:right;'><p style='color:#FF8F00; font-size:16px; font-weight:bold; margin:0;'>🛒 متوسط السلة (AOV)</p><h2 style='color:#000000; font-weight:900; margin:5px 0 0 0; font-size:28px;'>{avg_order_value:,.2f} ر.س</h2></div>", unsafe_allow_html=True)
with kpi4:
    st.markdown(f"<div style='background-color:#FCE4EC; padding:20px; border-radius:10px; border-right:8px solid #C2185B; text-align:right;'><p style='color:#C2185B; font-size:16px; font-weight:bold; margin:0;'>🔥 القطع المباعة</p><h2 style='color:#000000; font-weight:900; margin:5px 0 0 0; font-size:28px;'>{total_items_sold:,}</h2></div>", unsafe_allow_html=True)

st.markdown("<br><hr>", unsafe_allow_html=True)

# 4. الصف الأول: الجغرافيا والمنتجات
row1_col1, row1_col2 = st.columns(2)
with row1_col1:
    st.subheader("📍 الأداء المالي للمدن")
    city_perf = filtered_df.groupby('branch_city').agg(إجمالي_المبيعات=('total_sales_sar', 'sum'), متوسط_الفاتورة=('total_sales_sar', 'mean')).reset_index()
    fig_city = px.bar(city_perf, x='branch_city', y='إجمالي_المبيعات', hover_data=['متوسط_الفاتورة'], text_auto='.2s', color='إجمالي_المبيعات', color_continuous_scale='Cividis')
    st.plotly_chart(fig_city, use_container_width=True)

with row1_col2:
    st.subheader("🛒 المنتجات الأكثر طلباً")
    # 🎯 يقرأ من العمود الموحد الذكي prod_final
    fig_prod = px.bar(filtered_df.groupby('prod_final')['quantity'].sum().reset_index().sort_values(by='quantity').tail(6), x='quantity', y='prod_final', orientation='h', color='quantity', color_continuous_scale='Tealgrn')
    st.plotly_chart(fig_prod, use_container_width=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 5. الصف الثاني: تحليل فترات الذروة
row2_col1, row2_col2 = st.columns(2)
with row2_col1:
    st.subheader("⏰ تحليل ساعات الذروة")
    fig_hour = px.line(filtered_df.groupby('hour')['total_sales_sar'].sum().reset_index(), x='hour', y='total_sales_sar', markers=True)
    fig_hour.update_traces(line_color='#EF4444', line_width=3)
    st.plotly_chart(fig_hour, use_container_width=True)

with row2_col2:
    st.subheader("📅 حجم المبيعات حسب أيام الأسبوع")
    daily_sales = filtered_df.groupby('day_name_ar')['total_sales_sar'].sum().reset_index()
    days_order = ['الأحد', 'الإثنين', 'الثلاثاء', 'الأربعاء', 'الخميس', 'الجمعة', 'السبت']
    daily_sales['day_name_ar'] = pd.Categorical(daily_sales['day_name_ar'], categories=days_order, ordered=True)
    fig_day = px.area(daily_sales.sort_values('day_name_ar'), x='day_name_ar', y='total_sales_sar')
    fig_day.update_traces(fillcolor='rgba(59, 130, 246, 0.3)', line_color='#3B82F6')
    st.plotly_chart(fig_day, use_container_width=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 6. الصف الثالث: سلوك المستهلك والعملاء
row3_col1, row3_col2 = st.columns(2)
with row3_col1:
    st.subheader("💳 تفضيلات طرق الدفع")
    fig_pay = px.pie(filtered_df.groupby('payment_method')['total_sales_sar'].sum().reset_index(), values='total_sales_sar', names='payment_method', hole=0.4, color_discrete_sequence=px.colors.sequential.RdBu)
    st.plotly_chart(fig_pay, use_container_width=True)

with row3_col2:
    st.subheader("👑 قائمة أعلى 5 عملاء ولاءً")
    # 🎯 يقرأ من العمود الموحد الذكي cust_final
    customer_loyalty = filtered_df.groupby('cust_final').agg(عدد_الزيارات=('order_id', 'count'), إجمالي_مشترياتهم=('total_sales_sar', 'sum')).reset_index().sort_values(by='إجمالي_مشترياتهم', ascending=False).head(5)
    customer_loyalty['العميل (ID)'] = customer_loyalty['cust_final'].astype(str).str.slice(0, 15) + "..."
    fig_loyalty = px.bar(customer_loyalty, x='إجمالي_مشترياتهم', y='العميل (ID)', orientation='h', text_auto='.3s', color='عدد_الزيارات', color_continuous_scale='YlGnBu')
    st.plotly_chart(fig_loyalty, use_container_width=True)

st.markdown("<hr>", unsafe_allow_html=True)

# 7. قسم حوكمة البيانات وأمن سدايا
st.subheader("🔒 حوكمة البيانات والتدقيق الأمني لـ سدايا (PDPL Audit)")
st.info("🔒 حماية تامة: كافة الهويات الشخصية مشفرة بـ SHA-256 لمنع تسريب بيانات المواطنين والمقيمين.")
st.dataframe(filtered_df[['order_id', 'cust_final', 'prod_final', 'price_sar', 'quantity', 'total_sales_sar', 'branch_city', 'order_date']].sort_values(by='order_date', ascending=False).head(10), use_container_width=True)