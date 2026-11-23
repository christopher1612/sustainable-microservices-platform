FROM python:3.12-slim
WORKDIR /app
COPY requisitos.txt /app/requisitos.txt
RUN pip install --no-cache-dir --no-deps --require-hashes -r /app/requisitos.txt
COPY envio.py /app/envio.py
USER 65534
EXPOSE 8080
ENTRYPOINT ["python", "-u", "/app/envio.py"]
