FROM python:3.10.16-slim

# Envs
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# XGBoost OpenMP (Debian)
RUN apt-get update && apt-get install -y --no-install-recommends libgomp1 \
    && rm -rf /var/lib/apt/lists/*

# Install uv
RUN pip install --no-cache-dir uv

# Copy deps and install
COPY pyproject.toml .
RUN uv pip compile --quiet pyproject.toml --output-file=requirements.txt \
 && uv pip install --system --no-cache-dir -r requirements.txt

# Copy all app code 
COPY . .

EXPOSE 8080
ENV PORT=8080

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8080"]
