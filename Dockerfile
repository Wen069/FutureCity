FROM python:3.12-slim

WORKDIR /app
COPY . .

ENV PORT=8686
EXPOSE 8686

CMD ["python3", "tools/cnb_static_server.py"]
