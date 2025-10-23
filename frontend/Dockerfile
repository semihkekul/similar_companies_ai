FROM python:3.12-slim

WORKDIR /frontend

COPY ./frontend .

RUN pip install -r requirements.txt

# Expose the port NiceGUI will run on
EXPOSE 8080

# Run the app
CMD ["python", "main.py"]