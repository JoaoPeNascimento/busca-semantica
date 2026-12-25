FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    HF_HOME=/cache/huggingface

WORKDIR /app

# PyTorch somente CPU: evita baixar as bibliotecas CUDA e reduz bastante a imagem
RUN pip install --no-cache-dir torch==2.10.0 --index-url https://download.pytorch.org/whl/cpu

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py ingest.py search.py ./

# Executa sem root; as pastas existem antes para que os volumes herdem o dono correto
RUN useradd --create-home appuser \
    && mkdir -p /app/chroma_db /cache/huggingface \
    && chown -R appuser:appuser /app /cache
USER appuser

EXPOSE 8501

HEALTHCHECK --interval=15s --timeout=5s --start-period=180s --retries=5 \
    CMD ["python", "-c", "import urllib.request as u; u.urlopen('http://127.0.0.1:8501/_stcore/health', timeout=4)"]

# Na primeira execução (banco ainda inexistente), faz a ingestão antes de abrir a interface
CMD ["sh", "-c", "[ -f chroma_db/chroma.sqlite3 ] || python ingest.py || exit 1; exec streamlit run app.py --server.port=8501 --server.address=0.0.0.0 --server.headless=true --browser.gatherUsageStats=false"]
