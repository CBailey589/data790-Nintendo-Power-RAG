
FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .

RUN pip install --no-cache-dir -r requirements.txt

COPY entrypoint.py .
COPY backup.py .

RUN mkdir -p /mnt/mlflow/artifacts

EXPOSE 5000

CMD ["python", "entrypoint.py"]
