FROM python:3.12-slim
WORKDIR /app
COPY app/server.py .
ARG APP_VERSION=dev
ENV APP_VERSION=$APP_VERSION \
    APP_HOST=0.0.0.0 \
    APP_PORT=8080
EXPOSE 8080
USER nobody
CMD ["python", "server.py"]

