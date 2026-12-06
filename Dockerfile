FROM python:3.11.11-slim
WORKDIR /app
COPY requirements.txt pyproject.toml Makefile ./
RUN pip install --no-cache-dir -r requirements.txt
COPY src ./src
COPY tests ./tests
ENV PYTHONPATH=/app/src
CMD ["python", "-m", "mm.bench"]

