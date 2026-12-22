FROM python:3.11-slim

ENV PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1
WORKDIR /app

COPY requirements.txt .
RUN pip install -r requirements.txt

COPY . .
RUN useradd -m bot && mkdir -p /data && chown -R bot /data
USER bot

EXPOSE 8080
CMD ["python", "bot.py"]
