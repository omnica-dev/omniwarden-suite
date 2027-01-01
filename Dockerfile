FROM python:3.12-slim
WORKDIR /app
COPY src ./src
COPY scripts ./scripts
ENV PYTHONPATH=/app/src OMNIWARDEN_HOST=0.0.0.0 OMNIWARDEN_PORT=8765 OMNIWARDEN_DB=/data/omniwarden.db
RUN mkdir -p /data && adduser --disabled-password --gecos "" omniwarden && chown -R omniwarden /data /app
USER omniwarden
EXPOSE 8765
HEALTHCHECK --interval=30s --timeout=3s CMD python3 scripts/healthcheck.py
CMD ["python3","-m","omniwarden","serve"]
