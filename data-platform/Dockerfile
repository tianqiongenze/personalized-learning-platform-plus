FROM 10.167.2.175:30500/base/python:3.13-slim
WORKDIR /app
RUN pip install --no-cache-dir "litestar[standard]>=2.15,<3" "granian>=2.4,<3" pydantic pyiceberg pyarrow s3fs
COPY adapters ./adapters
COPY simulation ./simulation
COPY server ./server
COPY static ./static
ENV PYTHONPATH=/app
EXPOSE 8095
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8095/health')"
CMD ["granian", "--interface", "asgi", "--host", "0.0.0.0", "--port", "8095", "--workers", "1", "server.main:app"]
