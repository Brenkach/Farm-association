"""Створює CloudWatch Alarm і канал сповіщень (SNS -> SQS).

    docker compose run --rm tools python scripts/setup_alarms.py

Кожен alarm надсилає повідомлення в SNS-топік при переході в ALARM і назад в OK.
На топік підписана черга SQS, тож сповіщення можна прочитати й перевірити.
"""

import json

from common import ALARM_PERIOD, ALARMS, NAMESPACE, QUEUE_NAME, SERVICE_DIMENSIONS, TOPIC_NAME, client


def create_notification_channel():
    sns, sqs = client("sns"), client("sqs")
    topic_arn = sns.create_topic(Name=TOPIC_NAME)["TopicArn"]
    queue_url = sqs.create_queue(QueueName=QUEUE_NAME)["QueueUrl"]
    queue_arn = sqs.get_queue_attributes(QueueUrl=queue_url, AttributeNames=["QueueArn"])["Attributes"]["QueueArn"]

    # дозвіл SNS-топіку писати в чергу
    policy = {
        "Version": "2012-10-17",
        "Statement": [{
            "Effect": "Allow",
            "Principal": {"Service": "sns.amazonaws.com"},
            "Action": "sqs:SendMessage",
            "Resource": queue_arn,
            "Condition": {"ArnEquals": {"aws:SourceArn": topic_arn}},
        }],
    }
    sqs.set_queue_attributes(QueueUrl=queue_url, Attributes={"Policy": json.dumps(policy)})
    sns.subscribe(TopicArn=topic_arn, Protocol="sqs", Endpoint=queue_arn,
                  Attributes={"RawMessageDelivery": "true"})
    print(f"SNS-топік:  {topic_arn}")
    print(f"SQS-черга:  {queue_url}")
    return topic_arn


def create_alarms(topic_arn):
    cloudwatch = client("cloudwatch")
    for alarm in ALARMS:
        cloudwatch.put_metric_alarm(
            AlarmName=alarm["AlarmName"],
            AlarmDescription=alarm["AlarmDescription"],
            Namespace=NAMESPACE,
            MetricName=alarm["MetricName"],
            Dimensions=SERVICE_DIMENSIONS,
            Statistic=alarm["Statistic"],
            Period=ALARM_PERIOD,
            EvaluationPeriods=1,
            DatapointsToAlarm=1,
            Threshold=alarm["Threshold"],
            ComparisonOperator="GreaterThanThreshold",
            TreatMissingData="notBreaching",   # немає трафіку — не тривога
            Unit=alarm["Unit"],
            AlarmActions=[topic_arn],
            OKActions=[topic_arn],
        )
    names = [a["AlarmName"] for a in ALARMS]
    print("\nCloudWatch Alarm:")
    for alarm in cloudwatch.describe_alarms(AlarmNames=names)["MetricAlarms"]:
        print(f"  {alarm['AlarmName']:<28} {alarm['MetricName']:<10} {alarm['Statistic']} "
              f"{alarm['ComparisonOperator']} {alarm['Threshold']:g} за {alarm['Period']} с "
              f"-> {alarm['StateValue']}")


def main():
    topic_arn = create_notification_channel()
    create_alarms(topic_arn)


if __name__ == "__main__":
    main()
