import boto3
import csv
import os
import json
from botocore.exceptions import ClientError, BotoCoreError
from datetime import datetime, timedelta, timezone

REGION = "ap-south-1"
IDLE_THRESHOLD = 5.0

total_monthly_cost = 0.0
total_potential_savings = 0.0
instance_type_costs = {}

PROTECTED_INSTANCE_ID = "i-0fb090cf065b51f1e"

REPORT_DIR = "reports"
REPORT_FILE = os.path.join(REPORT_DIR, "cost_optimizer_report.csv")

os.makedirs(REPORT_DIR, exist_ok=True)
ec2 = boto3.client("ec2", region_name=REGION)
cloudwatch = boto3.client("cloudwatch", region_name=REGION)
pricing = boto3.client("pricing", region_name="us-east-1")
def get_hourly_price(instance_type):
    try:
        response = pricing.get_products(
            ServiceCode="AmazonEC2",
            Filters=[
                {"Type": "TERM_MATCH", "Field": "location",
                 "Value": "Asia Pacific (Mumbai)"},
                {"Type": "TERM_MATCH", "Field": "instanceType",
                 "Value": instance_type},
                {"Type": "TERM_MATCH", "Field": "operatingSystem",
                 "Value": "Linux"},
                {"Type": "TERM_MATCH", "Field": "tenancy",
                 "Value": "Shared"},
                {"Type": "TERM_MATCH", "Field": "preInstalledSw",
                 "Value": "NA"},
                {"Type": "TERM_MATCH", "Field": "capacitystatus",
                 "Value": "Used"}
            ],
            MaxResults=100
        )

        for item in response["PriceList"]:
            product = json.loads(item)

            if product["product"]["attributes"].get("usagetype") != \
                    "APS3-BoxUsage:" + instance_type:
                continue

            terms = product.get("terms", {}).get("OnDemand", {})

            for term in terms.values():
                for dimension in term["priceDimensions"].values():
                    if dimension.get("unit") == "Hrs":
                        price = dimension["pricePerUnit"].get("USD")
                        if price is not None:
                            return float(price)

        return None

    except (ClientError, BotoCoreError) as error:
        print("AWS Pricing API Error:", error)
        return None
end_time = datetime.now(timezone.utc)
start_time = end_time - timedelta(hours=24)

try:
    response = ec2.describe_instances()
except (ClientError, BotoCoreError) as error:
    print("AWS EC2 API Error:", error)
    exit()

report_data = []

print("\n===== AWS COST OPTIMIZER REPORT =====\n")

for reservation in response["Reservations"]:
    for instance in reservation["Instances"]:

        instance_id = instance["InstanceId"]
        state = instance["State"]["Name"]
        instance_type = instance["InstanceType"]
        hourly_price = get_hourly_price(instance_type)
        if hourly_price is not None:
           monthly_cost = hourly_price * 730
        else:
            monthly_cost = ""
            print("Warning: Pricing unavailable for" , instance_type)

        average_cpu = ""
        max_cpu = ""
        datapoint_count = 0

        if instance_id == PROTECTED_INSTANCE_ID:
            recommendation = "Protected - Cost Optimizer server"

        elif state != "running":
            recommendation = "Instance is not running"

        else:
            metrics = cloudwatch.get_metric_statistics(
                Namespace="AWS/EC2",
                MetricName="CPUUtilization",
                Dimensions=[
                    {"Name": "InstanceId", "Value": instance_id}
                ],
                StartTime=start_time,
                EndTime=end_time,
                Period=300,
                Statistics=["Average"]
            )

            datapoints = metrics["Datapoints"]
            datapoint_count = len(datapoints)

            if datapoints:
                average_cpu = sum(
                    point["Average"] for point in datapoints
                ) / datapoint_count

                max_cpu = max(
                    point["Average"] for point in datapoints
                )

                if average_cpu < IDLE_THRESHOLD:
                    recommendation = "Potentially idle - investigate"
                else:
                    recommendation = "Active workload"

            else:
                recommendation = "Insufficient CPU data"

        print("Instance ID:", instance_id)
        print("Instance Type:", instance_type)
        print("State:", state)
        print("Average CPU:", average_cpu)
        print("Maximum CPU:", max_cpu)
        print("Datapoints:", datapoint_count)
        print("Recommendation:", recommendation)
        if recommendation == "Potentially idle - investigate" and monthly_cost != "":
              potential_savings = monthly_cost
        else:
             potential_savings = 0.0
        if monthly_cost != "":
            total_monthly_cost += monthly_cost
        if monthly_cost != "":
            if instance_type in instance_type_costs:
                instance_type_costs[instance_type] += monthly_cost
            else:
                instance_type_costs[instance_type] = monthly_cost
        
        total_potential_savings += potential_savings
        print("Potential Monthly Savings: $", round(potential_savings, 2))
        print("--------------------------------")

        report_data.append({
            "Instance ID": instance_id,
            "Instance Type": instance_type,
            "State": state,
            "Average CPU (%)": average_cpu,
            "Maximum CPU (%)": max_cpu,
            "CPU Datapoints": datapoint_count,
            "Recommendation": recommendation,
            "Hourly Price (USD)": (
              f"${hourly_price:.5f}" if hourly_price is not None else ""
              ),
             "Estimated Monthly Cost (USD)": (
                  f"${monthly_cost:.2f}" if monthly_cost != "" else ""
              ),
              "Potential Monthly Savings (USD)": f"${potential_savings:.2f}"
        })

# Generate CSV report
fieldnames = [
    "Instance ID",
    "Instance Type",
    "State",
    "Average CPU (%)",
    "Maximum CPU (%)",
    "CPU Datapoints",
    "Recommendation",
    "Hourly Price (USD)",
    "Estimated Monthly Cost (USD)",
    "Potential Monthly Savings (USD)"
]

with open(REPORT_FILE, "w", newline="") as csvfile:
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(report_data)
print("\n===== INSTANCE TYPE COST BREAKDOWN =====")

for instance_type, cost in instance_type_costs.items():
    print(instance_type, ":", "$", round(cost, 2))
print("\n===== AWS COST SUMMARY =====")
print("Total Estimated Monthly Cost: $", round(total_monthly_cost, 2))
print("Total Potential Monthly Savings: $", round(total_potential_savings, 2))
print("--------------------------------")
print("\nCSV report generated successfully!")
print("Report Generated At:", datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
print("Report location:", REPORT_FILE)
