CREATE OR REPLACE STORAGE INTEGRATION s3_youtube_int
  TYPE = EXTERNAL_STAGE
  STORAGE_PROVIDER = 'S3'
  ENABLED = TRUE
  STORAGE_AWS_ROLE_ARN = 'arn:aws:iam::<ACCOUNT_ID>:role/snowflake-s3-reader' -- Write Your Amazon Account ID in <ACCOUNT_ID> 
  STORAGE_ALLOWED_LOCATIONS = ('s3://<BUCKET_NAME>/youtube/reporting/'); -- Write Your Amazon s3 Bucket in <BUCKET_NAME>

DESC INTEGRATION s3_youtube_int;
