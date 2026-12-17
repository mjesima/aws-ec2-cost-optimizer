AWS Cost Optimizer – EC2 Cost Analysis and Idle Instance Detection

1. Project Overview

AWS Cost Optimizer is a Python-based cloud cost analysis tool that monitors Amazon EC2 instances, evaluates CPU utilization, retrieves On-Demand pricing, and estimates monthly infrastructure costs.

The project uses AWS SDK for Python (Boto3), Amazon CloudWatch, and the AWS Pricing API to generate cost reports and identify potentially idle instances.

2. Problem Statement

Running cloud infrastructure without monitoring resource utilization can lead to unnecessary AWS expenses.

This project helps identify potentially underutilized EC2 instances and provides cost estimates to support better cloud resource management.

3. Technologies Used

- Amazon Web Services (AWS)
- Amazon EC2
- Amazon CloudWatch
- AWS Pricing API
- Python 3
- Boto3
- AWS CLI
- CSV reporting
- Linux (Amazon Linux 2023)

4. Architecture and Workflow

1. Python connects to AWS using Boto3.
2. EC2 API retrieves instance information.
3. CloudWatch provides CPU utilization metrics.
4. The application evaluates CPU utilization against a configurable idle threshold.
5. AWS Pricing API retrieves On-Demand hourly pricing.
6. The application estimates monthly costs using 730 hours.
7. Potential monthly savings are estimated for instances classified as potentially idle.
8. A CSV report is generated with instance details, costs, and recommendations.

5. Key Features

- EC2 instance discovery
- CPU utilization monitoring
- Potentially idle instance identification
- AWS On-Demand pricing retrieval
- Estimated monthly cost calculation
- Potential monthly savings estimation
- Instance-type cost breakdown
- AWS API error handling
- CSV report generation
- Protected monitoring instance to prevent recommending the application server for shutdown

6. Project Configuration

- AWS Region: ap-south-1 (Mumbai)
- Idle CPU Threshold: 5%
- Monthly Estimation Period: 730 hours
- Pricing API Region: us-east-1
- Pricing Model: Linux On-Demand, Shared Tenancy

7. Installation

Clone the repository:

git clone YOUR_GITHUB_REPOSITORY_URL
cd cost-optimizer

Install dependencies:

pip3 install -r requirements.txt

Configure AWS credentials or attach an appropriate IAM role to the EC2 instance.

Required permissions include:

- ec2:DescribeInstances
- cloudwatch:GetMetricStatistics
- cloudwatch:ListMetrics
- pricing:GetProducts

8. Execution

Run the application:

python3 ec2_detector.py

The application displays:

- EC2 instance information
- CPU utilization analysis
- Cost recommendations
- Estimated monthly costs
- Potential monthly savings
- Instance-type cost breakdown

9. Generated Report

The application generates:

"reports/cost_optimizer_report.csv"

The CSV report includes:

- Instance ID
- Instance Type
- State
- Average CPU utilization
- Maximum CPU utilization
- CPU datapoint count
- Recommendation
- Hourly price
- Estimated monthly cost
- Potential monthly savings

10. Current Project Limitations

- Idle classification is based primarily on CPU utilization.
- Limited or missing CloudWatch datapoints can affect analysis.
- Monthly cost is an estimate based on 730 hours of On-Demand compute pricing.
- Actual AWS bills may differ due to storage, networking, taxes, discounts, credits, and other charges.
- The application provides recommendations only; it does not automatically stop or terminate instances.

11. Future Enhancements

- Interactive cost monitoring dashboard
- Additional metrics such as network and memory utilization
- Automated scheduled cost reports
- Email or SNS notifications
- Multi-region cost analysis
- Advanced idle-resource detection

12. Project Outcome

Developed a Python-based AWS cost analysis application that integrates EC2, CloudWatch, and AWS Pricing API to monitor infrastructure utilization, estimate monthly costs, and generate actionable cost optimization reports.

---

Project: AWS Cost Optimizer
Category: Cloud Computing / AWS / Python
Status: Core implementation completed; documentation and portfolio preparation in progress.
