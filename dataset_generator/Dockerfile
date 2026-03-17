FROM python:3.12-slim

# Не пишемо .pyc і не буферим stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app/dataset_generator

# Спочатку залежності (для кеша)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Потім код
COPY . .

CMD ["python", "main.py"]
