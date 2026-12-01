FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY promote_admin.py app.py database.py ./
COPY controllers/ ./controllers/
COPY schemas/ ./schemas/
COPY models/ ./models/
COPY migrations/ ./migrations/
CMD ["sh","-c","exec uvicorn app:app --host 0.0.0.0 --port \"${PORT:-8000}\""]
