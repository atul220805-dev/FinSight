FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt && useradd -m analyst
COPY app app
COPY examples/Cedar.pdf examples/Lumen.pdf examples/
ENV FINSIGHT_DB=/home/analyst/reports.db
USER analyst
EXPOSE 8000
CMD ["python","-m","uvicorn","app.main:app","--host","0.0.0.0","--port","8000"]
