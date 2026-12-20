FROM python:3.12-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY importar_experimentos.py arrancar.py manifest.json inventario.json ./
COPY evidencias ./evidencias
ENV PYTHONUNBUFFERED=1
EXPOSE 5000
CMD ["python","arrancar.py","--host","0.0.0.0","--port","5000","--data","/data"]
