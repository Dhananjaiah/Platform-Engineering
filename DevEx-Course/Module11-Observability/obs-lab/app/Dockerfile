FROM python:3.15.2-alpine
RUN adduser -D -u 10001 app
COPY app.py /app/app.py
USER 10001
CMD ["python", "-u", "/app/app.py"]
