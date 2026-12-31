FROM python:3.12-slim
COPY probe.py /probe.py
USER 65534:65534
ENTRYPOINT ["python", "-IB", "/probe.py"]
