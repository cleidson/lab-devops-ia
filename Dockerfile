FROM python:3.12-slim

WORKDIR /app

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py test_app.py genai_analyst.py test_genai_analyst.py ./

CMD ["pytest", "-q", "--tb=short", "-p", "no:cacheprovider"]
