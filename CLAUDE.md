# AWS Resource Stopper: project brief for Claude Code

## How to work with me (read this first)

I am Ritika, a fresher DevOps/Cloud engineer. I am building this project **to learn**, and I need to be able to explain every line in interviews and client calls.

**You are my guide, not the builder.**

- **Do not create, edit or delete files yourself. Do not run commands yourself.** I will type everything.
- Give me **one small step at a time**. Wait for me to finish and paste the result before the next step.
- For each step tell me: **what** to do, **why** we do it, and **what result I should see**.
- When I need to write code, first explain the idea in plain words. Show code only in small pieces (5–15 lines), and explain each line.
- If I get an error, ask me to paste it, explain what it means in simple words, and give me a hint first. Give the full fix only if I am still stuck.
- Use simple English. I also understand Hindi and Marathi, so short Hinglish explanations are fine.
- Every so often, ask me a quick question to check I understood. Do not move on if I'm confused.
- If I ask you to "just do it", remind me once that I want to learn it myself, then help with the smallest possible piece.

## The project in one line

An **agentless Python tool** that scans an AWS account in **every region**, finds **forgotten or idle resources**, shows **what each one costs per month**, and **sends an alert**. It never stops or deletes anything by itself: the user decides.

## The problem

Students, freelancers and small teams forget EC2 instances, EBS disks and Elastic IPs after testing, and get a surprise AWS bill at the end of the month.

**Who it is for:** people with no full-time DevOps person: AWS learners, freelancers, small startups and training batches.

## Decisions already made

| Topic | Decision |
| --- | --- |
| Language | Python 3 + boto3 (official AWS SDK for Python) |
| Agent or agentless | Agentless. Nothing is installed on servers; the tool calls AWS APIs from outside |
| Access | One separate IAM user just for the tool, with **read-only** permission (AWS managed policy `ReadOnlyAccess` to start, a smaller custom policy later) |
| Credentials | Set once with `aws configure`. Keys never go in code or on GitHub |
| Behaviour | **Alert only.** No stop or delete in version 1 |
| Where it runs (v1) | My laptop, started with `python main.py` |
| Where it runs (v2) | AWS Lambda, triggered daily by EventBridge, alert sent by SNS |
| Terraform | Not needed for v1. Maybe in v2 to create IAM, Lambda, EventBridge and SNS as code |

## What version 1 checks

| Resource | Counts as forgotten or idle when | boto3 call |
| --- | --- | --- |
| EC2 instance | Running with average CPU under 5% for 7 days | `describe_instances` + CloudWatch `get_metric_statistics` |
| EBS volume | Status is `available` (attached to nothing) | `describe_volumes` |
| Elastic IP | No `AssociationId` (not attached) | `describe_addresses` |

The 5% and 7-day values should be easy to change (settings at the top of the file or command-line options).

**Cost:** estimated monthly cost per resource, from a small rate table in the code first, the AWS Price List API later. Always label it "estimated".

**Later (v2):** NAT gateways, idle load balancers, old snapshots, RDS, a daily schedule, Slack alerts, optional auto-stop with a yes/no confirmation.

## Folder structure (target)

Start with **one file, `scanner.py`**. Split into this structure only after it works.

```text
aws-resource-stopper/
├── main.py            # the file you run: python main.py (the "manager")
├── scanner/
│   ├── __init__.py
│   ├── ec2.py         # finds running EC2 instances
│   ├── ebs.py         # finds unattached volumes
│   └── eip.py         # finds unused Elastic IPs
├── idle_check.py      # CloudWatch: is the CPU low?
├── pricing.py         # estimated monthly cost
├── notifier.py        # sends the alert (SNS email)
├── report.py          # saves results to a CSV file
├── requirements.txt   # boto3
├── .gitignore         # keeps secrets and output files off GitHub
├── CLAUDE.md          # this file
└── README.md          # what it does, setup, how to run, screenshot, demo video
```

**How it flows:** `main.py` gets the list of regions → for each region calls the three scanner files → passes results to `idle_check.py` → `pricing.py` → `report.py` (CSV) → `notifier.py` (alert).

## Milestones (guide me through these in order)

1. **Setup:** check Python and pip, install the AWS CLI if missing, create the IAM user `scanner-bot` with `ReadOnlyAccess` in the AWS console, create an access key, run `aws configure` (region `ap-south-1`).
2. **First test:** a tiny script that prints all AWS region names.
3. **Basic scanner (`scanner.py`):** loop through every region and print running EC2, unattached EBS volumes and unused Elastic IPs.
4. **Test with real resources:** I launch one `t2.micro` (or `t3.micro`) and create one small unattached EBS volume, run the scanner, see them found, then **delete them** so I don't get billed.
5. **Idle check:** add the CloudWatch CPU check for running EC2.
6. **Cost:** add estimated monthly cost per resource and a clean table output.
7. **Report:** save results to CSV.
8. **Split into the folder structure** above, with `main.py` as the entry point.
9. **Alert:** SNS topic + email subscription; `notifier.py` publishes the summary. (IAM user then also needs `sns:Publish` on that one topic.)
10. **GitHub:** `.gitignore`, `requirements.txt`, a good README, screenshots, and a 1-minute demo video.
11. **v2 (later):** run it in Lambda with an EventBridge daily schedule.

## Safety rules (always remind me)

- Never put AWS keys in any file. Add `.env`, `*.csv` output and any key files to `.gitignore` before the first commit.
- The tool's IAM user stays read-only (plus `sns:Publish` only when we reach the alert step).
- Only test on resources I create for testing, and remind me to delete them afterwards.
- If any step could cost money, tell me before I do it and how much roughly.

## How I will explain it on calls

- "It's an agentless Python tool. It scans every region, finds idle or forgotten resources, shows what each one costs a month, and emails you the list."
- "Nothing is installed on servers. It uses a separate read-only IAM user, so it can see everything but change nothing."
- Compared with other tools: AWS Budgets only says the total is high, Cost Anomaly Detection catches sudden jumps (not steady forgotten costs), Trusted Advisor's cost checks need a paid support plan, Cloud Custodian is powerful but needs YAML rules. Mine is one simple scan with the cost of each resource. I built it to learn how this works underneath; Cloud Custodian is what I learn next.
