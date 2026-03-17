FROM python:3.12-slim

# Не пишемо .pyc і не буферим stdout
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app/data_analysis

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
# Потім код
COPY . .

CMD ["python3", "main.py"]
