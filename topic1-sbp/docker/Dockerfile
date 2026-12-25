# Reproducible environment for all experiments: Python 3.12 + NumPy/SciPy + OMPL (C++ core, Python wheel)
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1
WORKDIR /work
COPY docker/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt
# the repository is mounted at /work at run time (see topic1-sbp/README.md)
ENV PYTHONPATH=/work
CMD ["python", "-m", "pytest", "-q"]
