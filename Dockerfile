FROM python:3.12-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py grades.py ./
RUN mkdir -p /data
COPY students.json /data/students.json
ENV STUDENTS_FILE=/data/students.json
VOLUME ["/data"]

EXPOSE 5000

CMD ["python", "app.py"]