"""AWS-specific setup operations and inspection. No provider selection or UI orchestration."""

import json, subprocess, sys
from .asset_aws import AWSCommandError, request as aws
from .storage_config import policies

ISSUER = "token.actions.githubusercontent.com"
POLICY_NAME = "SosoAssetRead"


def bucket_has_expiration(owner, run):
    try:
        lifecycle = run("s3api", "get-bucket-lifecycle-configuration", *owner)
    except AWSCommandError as error:
        if error.code == "NoSuchLifecycleConfiguration":
            return False
        raise
    rules = lifecycle.get("Rules")
    if not isinstance(rules, list) or any(
        not isinstance(rule, dict) or rule.get("Status") not in ("Enabled", "Disabled")
        for rule in rules
    ):
        raise ValueError("Lifecycle rules unverified: unexpected AWS response.")
    return any(
        rule["Status"] == "Enabled"
        and ("Expiration" in rule or "NoncurrentVersionExpiration" in rule)
        for rule in rules
    )


def verify(c, run=aws, *, bucket_only=False, show_passes=True):
    failures = []

    def check(label, operation, predicate):
        try:
            ok = bool(predicate(operation()))
            if show_passes or not ok:
                print(("PASS " if ok else "FAIL ") + label)
            if not ok:
                failures.append(label)
        except (
            OSError,
            RuntimeError,
            ValueError,
            KeyError,
            TypeError,
            subprocess.TimeoutExpired,
        ):
            print(
                "UNVERIFIED "
                + label
                + " (missing tool, insufficient read permissions, unexpected response, or timeout)"
            )
            failures.append(label)

    bucket = c["bucket"]
    check(
        "AWS account",
        lambda: run("sts", "get-caller-identity"),
        lambda d: d["Account"] == c["account"],
    )
    check(
        "bucket region",
        lambda: run(
            "s3api",
            "get-bucket-location",
            "--bucket",
            bucket,
            "--expected-bucket-owner",
            c["account"],
        ),
        lambda d: (
            (
                {"EU": "eu-west-1"}.get(
                    d.get("LocationConstraint"), d.get("LocationConstraint")
                )
                or "us-east-1"
            )
            == c["region"]
        ),
    )
    check(
        "bucket public access block",
        lambda: run(
            "s3api",
            "get-public-access-block",
            "--bucket",
            bucket,
            "--expected-bucket-owner",
            c["account"],
        ),
        lambda d: all(
            d["PublicAccessBlockConfiguration"].get(k) is True
            for k in (
                "BlockPublicAcls",
                "IgnorePublicAcls",
                "BlockPublicPolicy",
                "RestrictPublicBuckets",
            )
        ),
    )
    check(
        "bucket owner enforced",
        lambda: run(
            "s3api",
            "get-bucket-ownership-controls",
            "--bucket",
            bucket,
            "--expected-bucket-owner",
            c["account"],
        ),
        lambda d: (
            d["OwnershipControls"]["Rules"]
            == [{"ObjectOwnership": "BucketOwnerEnforced"}]
        ),
    )
    check(
        "bucket versioning status readable (off is supported)",
        lambda: run(
            "s3api",
            "get-bucket-versioning",
            "--bucket",
            bucket,
            "--expected-bucket-owner",
            c["account"],
        ),
        lambda d: d.get("Status") in (None, "Enabled", "Suspended"),
    )
    check(
        "SSE-S3 encryption (no KMS access required)",
        lambda: run(
            "s3api",
            "get-bucket-encryption",
            "--bucket",
            bucket,
            "--expected-bucket-owner",
            c["account"],
        ),
        lambda d: (
            all(
                x["ApplyServerSideEncryptionByDefault"]["SSEAlgorithm"] == "AES256"
                for x in d["ServerSideEncryptionConfiguration"]["Rules"]
            )
            and bool(d["ServerSideEncryptionConfiguration"]["Rules"])
        ),
    )
    owner = ["--bucket", bucket, "--expected-bucket-owner", c["account"]]
    check(
        "no active S3 lifecycle expiration rules",
        lambda: bucket_has_expiration(owner, run),
        lambda active: not active,
    )
    if bucket_only:
        return 1 if failures else 0
    if not c.get("subject"):
        print(
            "UNVERIFIED: GitHub workflow identity has not been saved. Rerun setup to complete GitHub access."
        )
        return 1
    check(
        "OIDC provider audience",
        lambda: run(
            "iam",
            "get-open-id-connect-provider",
            "--open-id-connect-provider-arn",
            f"arn:aws:iam::{c['account']}:oidc-provider/{ISSUER}",
        ),
        lambda d: (
            d["Url"].removeprefix("https://") == ISSUER
            and "sts.amazonaws.com" in d["ClientIDList"]
        ),
    )
    expected = policies(c)
    check(
        "exact role trust",
        lambda: run("iam", "get-role", "--role-name", c["role"]),
        lambda d: d["Role"]["AssumeRolePolicyDocument"] == expected["trust.json"],
    )
    check(
        "no attached managed role policies",
        lambda: run("iam", "list-attached-role-policies", "--role-name", c["role"]),
        lambda d: d["AttachedPolicies"] == [],
    )
    check(
        "only expected inline role policy",
        lambda: run("iam", "list-role-policies", "--role-name", c["role"]),
        lambda d: d["PolicyNames"] == [POLICY_NAME],
    )
    check(
        "exact GetObject-only policy",
        lambda: run(
            "iam",
            "get-role-policy",
            "--role-name",
            c["role"],
            "--policy-name",
            POLICY_NAME,
        ),
        lambda d: d["PolicyDocument"] == expected["read.json"],
    )
    if show_passes:
        print(
            "UNVERIFIED: actual GitHub OIDC token subject, environment protections, bucket/access-point grants, and live CI retrieval."
        )
    return 1 if failures else 0


def bucket_exists(owner, run=aws):
    """HEAD status alone cannot distinguish absence from denied access."""
    try:
        run("s3api", "head-bucket", *owner)
        return True
    except AWSCommandError as error:
        if error.code == "NoSuchBucket":
            return False
        if error.code not in ("404", "NotFound"):
            raise
    # GetBucketLocation has a structured error body, unlike HEAD. Preserve the
    # expected-owner check; never turn a generic status into creation permission.
    try:
        run("s3api", "get-bucket-location", *owner)
        return True
    except AWSCommandError as error:
        if error.code == "NoSuchBucket":
            return False
        raise


def bucket_setup(
    c, mode, versioning="disabled", run=aws, confirm=input, require_empty=True
):
    """Provision only after confirmation, or inspect an existing empty namespace."""
    account = run("sts", "get-caller-identity").get("Account")
    if account != c["account"]:
        raise ValueError("AWS account mismatch; stopping before any changes.")
    bucket = c["bucket"]
    owner = ["--bucket", bucket, "--expected-bucket-owner", c["account"]]
    if mode == "create":
        if not sys.stdin.isatty():
            raise ValueError(
                "Bucket creation requires an interactive terminal; piped approval is not accepted."
            )
        try:
            exists = bucket_exists(owner, run)
        except AWSCommandError as error:
            raise ValueError(
                "Bucket absence is UNVERIFIED. Access denied or ambiguous failure is not permission to create it."
            ) from error
        if exists:
            raise ValueError(
                "Bucket already exists. Rerun setup to check it; creation will not modify it."
            )
        print(
            f"\nCreate private S3 bucket {bucket} in AWS account {account} ({c['region']})."
        )
        print(
            f"Public access blocked, ACLs disabled, SSE-S3 encryption, versioning {versioning}."
        )
        print("S3 charges apply.")
        approval = "create " + bucket
        if confirm('Type exactly "' + approval + '" to approve: ').strip() != approval:
            print("Canceled. No bucket changes made.")
            return 1
        create = [
            "s3api",
            "create-bucket",
            "--bucket",
            bucket,
            "--region",
            c["region"],
            "--object-ownership",
            "BucketOwnerEnforced",
        ]
        if c["region"] != "us-east-1":
            create += [
                "--create-bucket-configuration",
                "LocationConstraint=" + c["region"],
            ]
        try:
            run(*create)
            run(
                "s3api",
                "put-public-access-block",
                *owner,
                "--public-access-block-configuration",
                "BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true",
            )
            run(
                "s3api",
                "put-bucket-encryption",
                *owner,
                "--server-side-encryption-configuration",
                json.dumps(
                    {
                        "Rules": [
                            {
                                "ApplyServerSideEncryptionByDefault": {
                                    "SSEAlgorithm": "AES256"
                                }
                            }
                        ]
                    }
                ),
            )
            if versioning == "enabled":
                run(
                    "s3api",
                    "put-bucket-versioning",
                    *owner,
                    "--versioning-configuration",
                    "Status=Enabled",
                )
        except Exception:
            print(
                "STOP: creation/setup failed. A bucket may now exist with only some settings applied. No rollback or deletion attempted. Inspect AWS before retrying; existing mode never repairs settings."
            )
            raise
    elif mode != "existing":
        raise ValueError("Unknown bucket mode.")
    # Each read must succeed; permission failures and malformed responses cannot pass.
    region = (
        run("s3api", "get-bucket-location", *owner).get("LocationConstraint")
        or "us-east-1"
    )
    if {"EU": "eu-west-1"}.get(region, region) != c["region"]:
        raise ValueError("Bucket region differs from configuration.")
    block = run("s3api", "get-public-access-block", *owner)[
        "PublicAccessBlockConfiguration"
    ]
    if not all(
        block.get(k) is True
        for k in (
            "BlockPublicAcls",
            "IgnorePublicAcls",
            "BlockPublicPolicy",
            "RestrictPublicBuckets",
        )
    ):
        raise ValueError(
            "Bucket must have all four public-access blocks enabled. Existing settings were not changed."
        )
    if run("s3api", "get-bucket-ownership-controls", *owner)["OwnershipControls"][
        "Rules"
    ] != [{"ObjectOwnership": "BucketOwnerEnforced"}]:
        raise ValueError(
            "Bucket must disable ACLs with BucketOwnerEnforced. Existing settings were not changed."
        )
    rules = run("s3api", "get-bucket-encryption", *owner)[
        "ServerSideEncryptionConfiguration"
    ]["Rules"]
    if not rules or any(
        r["ApplyServerSideEncryptionByDefault"]["SSEAlgorithm"] != "AES256"
        for r in rules
    ):
        raise ValueError(
            "Expected SSE-S3 encryption. KMS requires separately reviewed access policy changes."
        )
    version_status = run("s3api", "get-bucket-versioning", *owner).get(
        "Status", "NeverEnabled"
    )
    if version_status not in ("NeverEnabled", "Enabled", "Suspended"):
        raise ValueError("Unknown versioning status; cannot verify bucket.")
    if (
        mode == "create"
        and versioning == "disabled"
        and version_status != "NeverEnabled"
    ):
        raise ValueError(
            "Unexpected versioning state for new versioning-off bucket; inspect before proceeding."
        )
    if mode == "create" and versioning == "enabled" and version_status != "Enabled":
        raise ValueError(
            "Versioning is not enabled. Existing settings were not changed. Inspect the bucket before proceeding."
        )
    if bucket_has_expiration(owner, run):
        raise ValueError(
            "An active lifecycle expiration rule exists. Review its scope before using this bucket; setup conservatively stops and never changes lifecycle rules."
        )
    if require_empty:
        prefix = c["prefix"].rstrip("/") + "/" if c["prefix"] else ""
        current = run(
            "s3api",
            "list-objects-v2",
            *owner,
            "--prefix",
            prefix,
            "--max-keys",
            "1",
            "--no-paginate",
        )
        if (
            not isinstance(current.get("KeyCount"), int)
            or current.get("IsTruncated") is not False
        ):
            raise ValueError("Current object listing is incomplete or unverified.")
        if (
            current.get("Contents")
            or current.get("KeyCount", 0)
            or current.get("IsTruncated")
        ):
            raise ValueError(
                "Selected path is not empty. No files or bucket settings were changed in existing mode."
            )
        # Even an apparently empty path may contain hidden older versions/delete markers.
        historical = run(
            "s3api",
            "list-object-versions",
            *owner,
            "--prefix",
            prefix,
            "--max-keys",
            "1",
            "--no-paginate",
        )
        if historical.get("IsTruncated") is not False:
            raise ValueError("Historical object listing is incomplete or unverified.")
        if (
            historical.get("Versions")
            or historical.get("DeleteMarkers")
            or historical.get("IsTruncated")
        ):
            raise ValueError(
                "Selected path contains historical versions or delete markers. Choose another path; nothing was deleted."
            )
    location = "bucket root (no prefix)" if not c["prefix"] else "prefix " + c["prefix"]
    version_label = {"NeverEnabled": "off", "Enabled": "on", "Suspended": "suspended"}[
        version_status
    ]
    status = (
        "Bucket created and verified" if mode == "create" else "Bucket checks passed"
    )
    print(f"{status}: s3://{c['backup']}/ ({location}).")
    print(f"Versioning: {version_label}.")
    if require_empty:
        print("Destination is empty, including prior versions and delete markers.")
    else:
        print("Reusing the saved destination.")
    return 0
