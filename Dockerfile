# Day 24, Challenge A: one image that runs the API (and the dashboard, see docker-compose.yml).
# Build it:  docker build -t rossmann-assistant .

FROM python:3.12.8-slim-bookworm AS build
WORKDIR /app
COPY requirements.lock .
RUN python -m pip install --no-cache-dir --prefix=/install -r requirements.lock

FROM python:3.12.8-slim-bookworm
WORKDIR /app
RUN useradd --create-home --uid 10001 app
COPY --from=build /install /usr/local
COPY --chown=app:app . .
USER app
RUN python -m scripts.build_store && python -m scripts.build_sql_db
EXPOSE 8000
CMD ["uvicorn", "app.api:app", "--host", "0.0.0.0", "--port", "8000"]
