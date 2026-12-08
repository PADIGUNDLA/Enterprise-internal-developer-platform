FROM python:3.12-slim
WORKDIR /app
COPY portal/requirements.txt ./requirements.txt
RUN pip install --no-cache-dir -r requirements.txt
COPY portal ./portal
COPY templates ./templates
RUN useradd --create-home appuser && chown -R /app
USER appuser
ENV DEVOPSHUB_DB=/data/devopshub.db
CMD ["uvicorn", "portal.app:app", "--host", "0.0.0.0", "--port", "8000"]
