FROM python:3.12-slim
WORKDIR /app
COPY sondeo.py /app/sondeo.py
USER 65534
EXPOSE 8080
ENTRYPOINT ["python", "-u", "/app/sondeo.py"]
