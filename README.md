# AWS Cost Scanner

> A read-only Python tool that scans **every AWS region** every day, finds **forgotten resources that still cost money**, and shows an **estimated monthly cost** for each one. It runs automatically with **GitHub Actions**.

![Python](https://img.shields.io/badge/Python-3.12-blue?logo=python)
![boto3](https://img.shields.io/badge/AWS%20SDK-boto3-orange?logo=amazonaws)
![GitHub Actions](https://img.shields.io/badge/CI%2FCD-GitHub%20Actions-2088FF?logo=githubactions)
![Mode](https://img.shields.io/badge/mode-read--only-green)

---

## The problem

Students, freelancers and small teams often create AWS resources for testing and then forget them.
Two common examples:

- **EBS volumes** that are not attached to any server. They still cost money every month.
- **Elastic IPs** that are not attached to anything. AWS charges for them by the hour.

These are easy to miss because they can sit in **any of 17+ regions**, and the AWS console shows only one region at a time. The result is a surprise bill at the end of the month.

## What this tool does

- Gets the list of **all enabled AWS regions** automatically.
- In every region, finds:
  - **Unattached EBS volumes** (status `available`)
  - **Unused Elastic IPs** (no `AssociationId`)
- Shows an **estimated monthly cost** for each resource found.
- Runs **every day at 9:00 AM IST** using GitHub Actions, and can also be started by hand with one click.
- Is **read-only and alert-only**. It never stops, changes or deletes anything. You decide what to clean up.

## Architecture

```mermaid
flowchart LR
    A["GitHub Actions<br/>cron: daily 9:00 AM IST<br/>or manual run"] --> B["Configure AWS credentials<br/>from GitHub Secrets"]
    B --> C["main.py<br/>Python + boto3"]
    C --> D["EC2 API: describe_regions<br/>get all regions"]
    D --> E["Loop over every region"]
    E --> F["describe_volumes<br/>status = available"]
    E --> G["describe_addresses<br/>no AssociationId"]
    F --> H["Estimate monthly cost"]
    G --> H
    H --> I["Report printed in<br/>GitHub Actions logs"]
```

**How it flows, in words:**

1. GitHub Actions starts the job on a schedule (or when I click **Run workflow**).
2. The job loads the AWS keys from **GitHub repository secrets**. The keys are never in the code.
3. `main.py` asks AWS for the list of all regions.
4. For each region it asks for unattached EBS volumes and unused Elastic IPs.
5. It calculates an estimated monthly cost and prints the report in the job log.

## Tech and skills used

| Area | What I used |
| --- | --- |
| Programming | Python 3, boto3 (official AWS SDK for Python) |
| AWS services | EC2 APIs, EBS volumes, Elastic IPs, IAM |
| Security | Dedicated IAM user with **read-only** permission (least privilege), secrets management with GitHub Secrets |
| CI/CD | GitHub Actions workflow, scheduled with cron, manual trigger with `workflow_dispatch` |
| Automation | Daily scheduled scan, no server to manage |
| Tools | Git, GitHub, AWS CLI (`aws configure`), Python virtual environment |
| Cloud cost | Understanding of how idle EBS and Elastic IPs are billed |

## Project structure

```text
aws-cost-scanner/
├── main.py                      # the scanner
├── .github/
│   └── workflows/
│       └── scan.yml             # GitHub Actions daily schedule
├── docs/
│   └── screenshots/             # images used in this README
├── .gitignore                   # keeps venv/ and .DS_Store out of Git
└── README.md
```

## How to run it on your laptop

**Requirements:** Python 3, an AWS account, and the AWS CLI.

1. **Create a read-only IAM user** in the AWS console (for example `scanner-bot`), attach the AWS managed policy `ReadOnlyAccess`, and create an access key for it.

2. **Save the keys on your laptop** (they are stored in `~/.aws/`, not in the project):

   ```bash
   aws configure
   # Default region: ap-south-1
   ```

3. **Clone the project and install boto3:**

   ```bash
   git clone https://github.com/Ritika-work2025/aws-cost-scanner.git
   cd aws-cost-scanner
   python3 -m venv venv
   source venv/bin/activate
   pip install boto3
   ```

4. **Run the scan:**

   ```bash
   python main.py
   ```

## How the automation works

The file `.github/workflows/scan.yml` runs the scanner in the cloud every day.

| Part | Value | Why |
| --- | --- | --- |
| Trigger | `cron: '30 3 * * *'` | 03:30 UTC = **9:00 AM IST**, every day |
| Trigger | `workflow_dispatch` | lets me run it by hand from the Actions tab |
| Runner | `ubuntu-latest` | a fresh Linux machine from GitHub for each run |
| Steps | `actions/checkout@v4` | downloads the code |
|  | `actions/setup-python@v5` (Python 3.12) | installs Python |
|  | `pip install boto3` | installs the AWS SDK |
|  | `aws-actions/configure-aws-credentials@v4` | loads keys from secrets, region `ap-south-1` |
|  | `python main.py` | runs the scan |

**Secrets needed** (repo **Settings → Secrets and variables → Actions**):

- `AWS_ACCESS_KEY_ID`
- `AWS_SECRET_ACCESS_KEY`

**Result:** the workflow runs successfully in about **34 seconds**, scans **17 regions**, and found the account clean.

## Sample output

When it finds something (example values):

```text
EBS ap-south-1 vol-0abc123def4567890 10 GB ~$0.80/month
EIP us-east-1 3.91.xx.xx ~$3.60/month
Scanned 17 regions
```

When the account is clean:

```text
Scanned 17 regions
```

## Cost assumptions

These are **estimates**, not real bill amounts. Real prices change by region and volume type.

| Resource | Rate used | Example |
| --- | --- | --- |
| EBS volume | ~$0.08 per GB per month (gp3) | 10 GB = ~$0.80/month |
| Elastic IP (unused) | ~$0.005 per hour | ~$3.60/month |

## Security

- The tool uses a **separate IAM user** with **read-only** permission. It can see resources but cannot change or delete them.
- **No keys in code or in Git.** On the laptop they come from `aws configure`. In GitHub Actions they come from encrypted repository secrets.
- `.gitignore` keeps the virtual environment and system files out of the repo.
- The tool is **alert-only** by design, so a bug cannot delete anything.

## Limitations (honest list)

- Checks only **two resource types** right now: unattached EBS volumes and unused Elastic IPs.
- Costs are **approximate**, from a fixed rate, not from the AWS Price List API.
- The report is shown in the **GitHub Actions log** only. There is no email or Slack alert yet.
- Works on **one AWS account** at a time.
- Uses the broad `ReadOnlyAccess` policy. A smaller custom policy would be better.

## Roadmap

- [ ] **Email / Slack alert** with the list of resources and total estimated cost
- [ ] **Idle EC2 check**: running instances with low average CPU (CloudWatch) for 7 days
- [ ] **Serverless version**: AWS Lambda + EventBridge daily schedule + SNS email
- [ ] **Multiple AWS accounts**: cross-account IAM role with an external ID
- [ ] **Jenkins pipeline** version of the same daily scan
- [ ] Smaller custom IAM policy with only the permissions the tool needs
- [ ] More checks: old snapshots, idle load balancers, NAT gateways

## Screenshots

**Successful GitHub Actions run**

![GitHub Actions success](docs/screenshots/actions-success.png)

**Scan log (17 regions scanned)**

![Scan log](docs/screenshots/scan-log.png)

**Workflow file**

![Workflow](docs/screenshots/workflow.png)

#After Forget the EBS Volume On
<img width="1204" height="632" alt="Screenshot 2026-12-21 at 10 47 09 PM" src="https://github.com/user-attachments/assets/e1e124db-cea0-418b-8616-00bba2161da7" />


## Author

**Ritika**: DevOps and Cloud learner
GitHub: [@Ritika-work2025](https://github.com/Ritika-work2025)

I built this project to learn how AWS billing, boto3 and CI/CD work underneath, step by step.
