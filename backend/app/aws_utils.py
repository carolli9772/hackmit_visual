import boto3
from botocore.exceptions import NoCredentialsError

s3 = boto3.client("s3")

def upload_file_to_s3(file_path: str, bucket: str, key: str):
    try:
        s3.upload_file(file_path, bucket, key, ExtraArgs={'ContentType': 'video/mp4'})
        return f"https://{bucket}.s3.amazonaws.com/{key}"
    except NoCredentialsError:
        print("AWS credentials not found")
        return None

def generate_presigned_url(bucket: str, key: str, expires=3600):
    url = s3.generate_presigned_url(
        'get_object',
        Params={'Bucket': bucket, 'Key': key},
        ExpiresIn=expires
    )
    return url
