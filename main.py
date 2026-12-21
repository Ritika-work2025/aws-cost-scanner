import boto3

ec2 = boto3.client("ec2", region_name="ap-south-1")
regions = [r["RegionName"] for r in ec2.describe_regions()["Regions"]]

for region in regions:
    client = boto3.client("ec2", region_name=region)

    # 1. Unused EBS disks
    response = client.describe_volumes(
        Filters=[{"Name": "status", "Values": ["available"]}]
    )
    for vol in response["Volumes"]:
        cost = vol["Size"] * 0.08
        print(f"EBS  {region}  {vol['VolumeId']}  {vol['Size']} GB  ~${cost:.2f}/month")

    # 2. Unused Elastic IPs
    addresses = client.describe_addresses()["Addresses"]
    for ip in addresses:
        if "AssociationId" not in ip:
            print(f"EIP  {region}  {ip['PublicIp']}  not attached  ~$3.60/month")

print("Scanned", len(regions), "regions")

