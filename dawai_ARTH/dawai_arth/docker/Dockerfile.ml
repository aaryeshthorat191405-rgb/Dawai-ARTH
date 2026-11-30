FROM python:3.12-slim
WORKDIR /app
COPY ml ./ml
COPY tests ./tests
COPY app/src/main/assets ./app/src/main/assets
WORKDIR /app/ml
# Runs the regression tests, then the pipeline evaluation report.
CMD ["sh", "-c", "python -m unittest discover -s ../tests -v && python evaluate_pipeline.py"]
