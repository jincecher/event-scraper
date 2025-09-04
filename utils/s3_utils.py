import boto3
from config import AWS_ACCESS_KEY, AWS_SECRET_KEY, AWS_REGION, BUCKET_NAME, S3_IMAGE_FOLDER

def upload_image_to_s3(local_path, s3_filename):
    s3 = boto3.client(
        's3',
        aws_access_key_id=AWS_ACCESS_KEY,
        aws_secret_access_key=AWS_SECRET_KEY,
        region_name=AWS_REGION
    )

    s3_key = f"{S3_IMAGE_FOLDER}/{s3_filename}"

    try:
        s3.upload_file(local_path, BUCKET_NAME, s3_key, ExtraArgs={'ACL': 'public-read'})
        image_url = f"https://{BUCKET_NAME}.s3.{AWS_REGION}.amazonaws.com/{s3_key}"
        return image_url
    except Exception as e:
        print(f"❌ Failed to upload {local_path} to S3: {e}")
        return None
