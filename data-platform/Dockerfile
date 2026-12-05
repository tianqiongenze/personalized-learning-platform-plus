FROM 10.167.2.175:30500/base/python:3.13-slim
WORKDIR /app
RUN pip install --no-cache-dir fastapi uvicorn pydantic
COPY adapters ./adapters
COPY simulation ./simulation
COPY server ./server
ENV PYTHONPATH=/app
EXPOSE 8095
HEALTHCHECK --interval=30s --timeout=5s CMD python -c "import urllib.request;urllib.request.urlopen('http://localhost:8095/health')"
CMD ["uvicorn", "server.main:app", "--host", "0.0.0.0", "--port", "8095"]
