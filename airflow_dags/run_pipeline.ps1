Clear-Host
Write-Host "=== STARTING CLEAN DATA PIPELINE ===" -ForegroundColor Green

# 1. تصفير قاعدة البيانات أولاً بأسلوب الاتصال المباشر لضمان الاستقرار الكامل
Write-Host "🧹 [0/3] Cleaning up old data from PostgreSQL DWH..." -ForegroundColor Yellow
python -c "import psycopg2; conn = psycopg2.connect('postgresql://dwh_analytics:DwhPassword2026@localhost:5433/saudi_market_dwh'); cur = conn.cursor(); cur.execute('DROP TABLE IF EXISTS fact_sales;'); conn.commit(); cur.close(); conn.close()"

Start-Sleep -Seconds 2

# 2. توليد الداتا الجديدة
Write-Host "🚀 [1/3] Running: generate_mock_data.py" -ForegroundColor Cyan
python src/ingestion/generate_mock_data.py
if ($LASTEXITCODE -ne 0) { Write-Error "Step 1 Failed"; exit }

Start-Sleep -Seconds 2

# 3. الرفع إلى بحيرة البيانات MinIO
Write-Host "📦 [2/3] Running: extract_to_lake.py" -ForegroundColor Cyan
python src/ingestion/extract_to_lake.py
if ($LASTEXITCODE -ne 0) { Write-Error "Step 2 Failed"; exit }

Start-Sleep -Seconds 2

# 4. الصب في مستودع البيانات
Write-Host "📥 [3/3] Running: load_to_dwh.py" -ForegroundColor Cyan
python src/transformation/load_to_dwh.py

Write-Host "=== PIPELINE COMPLETED SUCCESSFULLY! ===" -ForegroundColor Gree