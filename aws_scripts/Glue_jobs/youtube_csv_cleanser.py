import sys

from pyspark.context import SparkContext
from pyspark.sql.functions import input_file_name, regexp_extract
from pyspark.sql.types import LongType

from awsglue.transforms import *
from awsglue.utils import getResolvedOptions
from awsglue.context import GlueContext
from awsglue.job import Job
from awsglue.dynamicframe import DynamicFrame

class YouTubeDataCleanser:
    def __init__(self):
        self.sc = SparkContext.getOrCreate()
        self.glueContext = GlueContext(self.sc)
        self.spark = self.glueContext.spark_session
        self.job = Job(self.glueContext)


    def extract(self, s3_source_path):
        """Pulls the raw CSV data directly from S3 using robust PySpark CSV parsing."""
        spark_df = self.spark.read.option("header", "true") \
        .option("multiLine", "true") \
        .option("quote", "\"") \
        .option("escape", "\"") \
        .csv(s3_source_path)
    
        # Add the 'region' column based on the folder partition
        spark_df = spark_df.withColumn("region", regexp_extract(input_file_name(), "region(.*)/", 1))

        # Convert back to a Glue DynamicFrame for the rest of your pipeline
        return DynamicFrame.fromDF(spark_df, self.glueContext, "extract")

    def transform(self, dynamic_frame):
        """Fixes data types using pure PySpark to prevent Parquet write crashes."""
        df = dynamic_frame.toDF()
        
        # Cast the numeric columns explicitly.
        df = df.withColumn("category_id", df["category_id"].cast(LongType())) \
               .withColumn("views", df["views"].cast(LongType())) \
               .withColumn("likes", df["likes"].cast(LongType())) \
               .withColumn("dislikes", df["dislikes"].cast(LongType())) \
               .withColumn("comment_count", df["comment_count"].cast(LongType()))
        df = df.dropna(subset=["category_id"])
        
        return DynamicFrame.fromDF(df, self.glueContext, "transform")

    def load(self, dynamic_frame, s3_target_path):
        """Write the cleansed data to Parquet, Partitioned by Region."""
        self.glueContext.write_dynamic_frame.from_options(
            frame=dynamic_frame,
            connection_type="s3",
            connection_options={
                "path": s3_target_path,
                "partitionKeys": ["region"]
            },
            format="glueparquet",
            transformation_ctx="load"
        )

if __name__ == "__main__":
    args = getResolvedOptions(sys.argv, ['JOB_NAME'])
    cleanser = YouTubeDataCleanser()
    cleanser.job.init(args['JOB_NAME'], args)

    # Variables
    SOURCE_PATH = "s3://pj-de-youtube-data-analysis-useast1-1344/youtube/raw_statistics/"
    TARGET_PATH = "s3://pj-de-youtube-cleaned-useast1-1344/youtube/cleansed_statistics/"
    
    # Execute the Pipline
    raw_dyf = cleanser.extract(SOURCE_PATH)
    cleansed_dyf = cleanser.transform(raw_dyf)
    cleanser.load(cleansed_dyf, TARGET_PATH)

    cleanser.job.commit()