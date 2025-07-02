# Dockerfile_data_processor
# Gunakan Python 3.9 Alpine sebagai base image (ringan)
FROM python:3.12-alpine

# Set working directory di dalam kontainer
WORKDIR /app

# Copy requirements.txt dan install dependencies
# (Pastikan semua dependency dari pip install Anda masuk ke requirements.txt)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy seluruh kode aplikasi Anda ke dalam kontainer
COPY app/ ./app/
COPY main.py .

# Perintah default untuk menjalankan skrip Anda saat kontainer di-start
CMD ["python", "main.py"]