FROM python:3.12-slim
RUN pip install --no-cache-dir pytest==8.4.2
WORKDIR /suite
COPY test_order.py test_isolation.py ./
COPY demo_state/__init__.py demo_state/
USER 65534:65534
ENTRYPOINT ["python","-B","-m","pytest","-q","-p","no:cacheprovider","--tb=short"]
