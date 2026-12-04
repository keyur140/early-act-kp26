# EARLY-ACT KP26 - KEYUR SHAILESHKUMAR PATEL (ORCID 0009-0008-5261-043X)
# Conducted independently; not an official Brunel University London project. Code licences: see NOTICE.md.
FROM python:3.13-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONPATH=src OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 MKL_NUM_THREADS=1
CMD ["python", "-m", "earlyact", "-h"]
