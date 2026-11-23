FROM python:3.12-slim
WORKDIR /app
COPY especimen.py /app/especimen.py
USER 65534
EXPOSE 8080
ENTRYPOINT ["python", "-u", "/app/especimen.py"]
