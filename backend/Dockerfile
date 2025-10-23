FROM python:3.13-slim AS base

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

COPY ./backend /backend
COPY ./model /model

WORKDIR /backend

ENV PYTHONPATH=/

RUN python -m pip install --upgrade pip 
RUN pip install -r requirements.txt

EXPOSE 9090

CMD ["uvicorn", "backend.main:app", "--host", "0.0.0.0", "--port", "9090", "--reload"]