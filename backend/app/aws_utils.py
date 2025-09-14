import boto3
from botocore.exceptions import NoCredentialsError
from botocore.config import Config

# Optimized S3 client configuration
config = Config(
    region_name='us-east-1',  # Adjust to your bucket region
    retries={'max_attempts': 3, 'mode': 'adaptive'},
    max_pool_connections=50
)
s3 = boto3.client("s3", config=config)

def upload_file_to_s3(file_path: str, bucket: str, key: str):
    try:
        from boto3.s3.transfer import TransferConfig

        # Optimized transfer configuration for uploads
        transfer_config = TransferConfig(
            multipart_threshold=1024 * 25,  # 25MB
            max_concurrency=10,
            multipart_chunksize=1024 * 25,
            use_threads=True
        )

        # Determine content type based on file extension
        content_type = 'video/mp4' if key.endswith('.mp4') else 'audio/mpeg'

        s3.upload_file(
            file_path,
            bucket,
            key,
            Config=transfer_config,
            ExtraArgs={'ContentType': content_type}
        )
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
