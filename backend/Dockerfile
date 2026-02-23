FROM python:3.11

WORKDIR /app

# Copy file dependency trước để cache build nhanh
COPY pyproject.toml uv.lock ./

# Cài uv
RUN pip install uv

# Install dependencies từ lockfile
RUN uv sync --frozen

# Copy toàn bộ source sau
COPY . .

# Run FastAPI
CMD ["uvicorn", "src.app.main:app", "--host", "0.0.0.0", "--port", "7860"]
