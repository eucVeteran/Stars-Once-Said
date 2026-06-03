FROM python:3.12-slim

WORKDIR /app

# Зависимости отдельным слоем — кэшируется между сборками.
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# BOT_TOKEN передаётся через переменную окружения сервиса.
# База кладётся в /data — подключи Railway Volume с mount path /data, чтобы
# данные пережили редеплой. (Инструкция VOLUME билдером Railway не поддерживается.)
ENV DB_PATH=/data/stars.db

CMD ["python", "main.py"]
