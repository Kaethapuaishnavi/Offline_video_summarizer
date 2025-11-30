FROM python:3.11-slim

# System deps
RUN apt-get update && apt-get install -y ffmpeg git libsndfile1 && rm -rf /var/lib/apt/lists/*

# Workdir
WORKDIR /app

# Copy requirements first (better caching)
COPY requirements.txt .

# Install CPU-only Torch to support transformers
RUN pip install --no-cache-dir --index-url https://download.pytorch.org/whl/cpu torch

# Install the rest
RUN pip install --no-cache-dir -r requirements.txt

# Copy project
COPY . .

# Expose port
EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
