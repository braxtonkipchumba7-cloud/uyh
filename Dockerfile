FROM ubuntu:22.04

# Install dependencies
RUN apt-get update && apt-get install -y python3 python3-pip wget libopenblas-dev

# Set working directory
WORKDIR /app

# Copy requirements and install
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy your app
COPY . .

# Download the model directly from Hugging Face during build
RUN mkdir -p models && cd models && \
    wget https://huggingface.co/TheBloke/DeepSeek-Coder-6.7B-instruct-GGUF/resolve/main/deepseek-coder-6.7b-instruct.Q4_K_M.gguf

# Expose port for Render
EXPOSE 10000

# Start app
CMD ["gunicorn", "--bind", "0.0.0.0:10000", "app:app"]

