FROM python:3.13-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

COPY ./embeddings_service /embeddings_service
COPY ./model /model
COPY ./embeddings_service/requirements.txt /embeddings_service/requirements.txt
WORKDIR /embeddings_service

ENV PYTHONPATH=/

RUN python -m pip install --upgrade pip 
RUN pip install -r requirements.txt

RUN apt-get update && apt-get install -y bash

EXPOSE 9191

CMD ["uvicorn", "embeddings_service.main:app", "--host", "0.0.0.0", "--port", "9191"]
#CMD ["tail", "-f", "/dev/null"]
