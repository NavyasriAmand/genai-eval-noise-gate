FROM python:3.12-slim
WORKDIR /app
COPY . .
ENV PYTHONPATH=/app/src
RUN python3 tools/check_repo_hygiene.py && python3 tools/check_lint.py && python3 tools/run_tests.py
ENTRYPOINT ["python3", "-m", "eval_noise_gate.cli"]
