import os
import urllib.parse
import pandas as pd
import awswrangler as wr

# destination bucket from environment variables
cleansed_bucket_path = os.environ['s3_cleansed_layer']

def lambda_handler(event, context):
    # Dynamically grab the bucket and file name from the S3 trigger event
    bucket = event['Records'][0]['s3']['bucket']['name']
    key = urllib.parse.unquote_plus(event['Records'][0]['s3']['object']['key'], encoding='utf-8')

    # ETL Pipeline (Extract, Transform, Load)
    try:
        # Extract data - Read the nested JSON from the Raw S3 bucket
        df = wr.s3.read_json(path=f"s3://{bucket}/{key}")
        # Transform data - Flatten the nested 'items' array into columns
        df_clean = pd.json_normalize(df['items'])
        # Load data - Write the flattened dataframe to the Cleansed S3 bucket as Parquet
        wr_response = wr.s3.to_parquet(
            df=df_clean,
            path=cleansed_bucket_path,
            dataset=True,
            mode="append"
        )
        return wr_response

    except Exception as e:
        print(f"Error processing object {key} from bucket {bucket}.")
        print(e)
        raise e
