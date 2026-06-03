FROM python:3.12-slim

WORKDIR /app

# Зависимости отдельным слоем — кэшируется между сборками.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# BOT_TOKEN передаётся через окружение (-e BOT_TOKEN=... или env-файл).
# База кладётся в /data — смонтируй том, чтобы данные пережили перезапуск.
ENV DB_PATH=/data/stars.db
VOLUME ["/data"]

CMD ["python", "main.py"]
