FROM python:3.12-alpine
RUN apk add --no-cache bash coreutils tzdata
WORKDIR /app
COPY run.py job.sh ./
# CRLF → LF 보호 + 실행권한 + 크론 등록(5분마다)
RUN sed -i 's/\r$//' /app/job.sh && chmod +x /app/job.sh \
 && echo "*/5 * * * * /app/job.sh >> /srv/logs/worker.log 2>&1" > /etc/crontabs/root
