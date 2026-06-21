-- 1. Create your database and schema
CREATE DATABASE YOUTUBE_ANALYTICS;
USE DATABASE YOUTUBE_ANALYTICS;
CREATE SCHEMA PUBLIC;

-- 2. Tell Snowflake the files are Parquet
CREATE OR REPLACE FILE FORMAT my_parquet_format
  TYPE = PARQUET;

-- 3. Create the Stage (The physical connection to the S3 folder)
CREATE OR REPLACE STAGE my_s3_stage
  STORAGE_INTEGRATION = s3_youtube_int
  URL = 's3://<BUCKET_NAME>/youtube/reporting/' -- Write Your Amazon s3 Bucket in <BUCKET_NAME>
  FILE_FORMAT = my_parquet_format;

-- 4. Query the AWS Data directly!
USE DATABASE YOUTUBE_ANALYTICS;
USE SCHEMA PUBLIC;
