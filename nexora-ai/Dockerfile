FROM node:22-slim AS web
WORKDIR /fe
COPY fe/package*.json ./
RUN npm install
COPY fe .
RUN VITE_API_URL=/api/v1 npm run build

FROM python:3.12-slim
WORKDIR /srv
COPY be/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY be .
COPY --from=web /fe/dist static
ENV STATIC_DIR=static
CMD ["sh","-c","alembic upgrade head && uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
