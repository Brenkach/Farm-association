# Контейнер з інструментами дослідження: boto3 (CloudWatch, SNS, SQS) і matplotlib (графіки).
# Сценарії монтуються з каталогу scripts/, результати пишуться в output/.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    MPLCONFIGDIR=/tmp/matplotlib

COPY requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt

WORKDIR /work
