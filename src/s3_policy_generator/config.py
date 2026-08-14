"""Static choices presented by the user interface."""

S3_ACTIONS = [
    "s3:AbortMultipartUpload",
    "s3:DeleteObject",
    "s3:GetBucketAcl",
    "s3:GetBucketLocation",
    "s3:GetBucketPolicy",
    "s3:GetBucketVersioning",
    "s3:GetLifecycleConfiguration",
    "s3:GetObject",
    "s3:GetObjectAcl",
    "s3:GetObjectVersion",
    "s3:ListBucket",
    "s3:ListBucketMultipartUploads",
    "s3:PutBucketAcl",
    "s3:PutBucketPolicy",
    "s3:PutBucketVersioning",
    "s3:PutLifecycleConfiguration",
    "s3:PutObject",
    "s3:PutObjectAcl",
]

CONDITION_OPERATORS = [
    "StringEquals",
    "StringNotEquals",
    "StringLike",
    "StringNotLike",
    "Bool",
    "ArnLike",
    "ArnEquals",
    "IpAddress",
    "NotIpAddress",
    "NumericEquals",
    "DateEquals",
]

PRINCIPAL_TYPES = [
    ("AWS", "AWS"),
    ("Service", "Service"),
    ("CanonicalUser", "CanonicalUser"),
]

PRINCIPAL_PRESETS = [
    ("*", "*"),
    ("AWS Account Root", "arn:aws:iam::123456789012:root"),
    ("IAM Role", "arn:aws:iam::123456789012:role/example-role"),
    ("IAM User", "arn:aws:iam::123456789012:user/example-user"),
    ("CloudFront Service", "cloudfront.amazonaws.com"),
]
