FROM python:3.12-slim
WORKDIR /app
COPY README.md pyproject.toml LICENSE ./
COPY src/flakehunter/*.py src/flakehunter/
RUN pip install --no-cache-dir . pytest && flakehunter --version
COPY demo_repo/pytest.ini demo_repo/
COPY demo_repo/tests/test_order.py demo_repo/tests/
COPY demo_repo/demo_state/__init__.py demo_repo/demo_state/
COPY tests/fixtures/slice/history tests/fixtures/slice/history
RUN mkdir reports && chown 65534 reports
USER 65534:65534
ENTRYPOINT ["flakehunter"]
CMD ["investigate","--history","tests/fixtures/slice/history","--repo","demo_repo"]
