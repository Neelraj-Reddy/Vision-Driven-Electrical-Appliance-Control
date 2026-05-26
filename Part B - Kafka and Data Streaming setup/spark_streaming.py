from pyspark.sql import SparkSession
from pyspark.sql.functions import col
import base64
import cv2
import numpy as np
from concurrent.futures import ThreadPoolExecutor
import json
import mysql.connector
from kafka import KafkaProducer
from ultralytics import YOLO

# Load YOLOv8 model
model = YOLO("yolov8n.pt")  # Using lightweight version for speed

# Initialize Spark session with all available cores
spark = SparkSession.builder \
    .appName("HDFS JSON Stream Processing with YOLOv8 - Parallel") \
    .master("local[*]") \
    .config("spark.sql.shuffle.partitions", "16").getOrCreate()

# Define input path in HDFS
input_path = "hdfs://localhost:9000/user/stream/jsons"

# Kafka Producer Configuration
producer = KafkaProducer(
    bootstrap_servers='localhost:9092',
    value_serializer=lambda v: json.dumps(v).encode('utf-8')
)

# MySQL Database Configuration
db_config = {
    "host": "localhost",
    "user": "test",
    "password": "1234",
    "database": "hadoop"
}

# Read JSON files as streaming DataFrame
df = spark.readStream \
    .format("json") \
    .schema("lab_id STRING, device_id STRING, timestamp STRING, image_data STRING") \
    .load(input_path)

# Select required columns
filtered_df = df.select(col("lab_id"), col("device_id"), col("timestamp"), col("image_data"))

# Decode base64 and detect humans using YOLOv8
def get_human_count(image_data):
    try:
        # Decode base64 image
        image_bytes = base64.b64decode(image_data)
        image_array = np.frombuffer(image_bytes, dtype=np.uint8)
        frame = cv2.imdecode(image_array, cv2.IMREAD_COLOR)

        if frame is None:
            print("Error: Decoded frame is None. Skipping frame...")
            return None

        # Run YOLOv8 model to detect people
        results = model(frame)
        human_count = 0
        for result in results:
            # Filter only for person class (class ID = 0 in COCO dataset)
            human_count += sum(1 for box in result.boxes.data if int(box[5]) == 0)

        return human_count

    except Exception as e:
        print(f"Error processing image: {e}")
        return None

# Send results to Kafka topic
def send_to_kafka(lab_id, device_id, timestamp, human_count):
    message = {
        "lab_id": lab_id,
        "device_id": device_id,
        "timestamp": timestamp,
        "human_count": human_count
    }
    producer.send('results', value=message)
    print(f"Sent to Kafka: {message}")

# Update MySQL database with results
def update_mysql(lab_id, device_id, timestamp, human_count):
    try:
        conn = mysql.connector.connect(**db_config)
        cursor = conn.cursor()

        # Create table if not exists
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS human_counts (
                lab_id VARCHAR(255),
                device_id VARCHAR(255),
                time_stamp VARCHAR(255),
                human_count INT
            )
        """)

        # Insert data
        insert_query = """
            INSERT INTO human_counts (lab_id, device_id, time_stamp, human_count)
            VALUES (%s, %s, %s, %s)
        """
        cursor.execute(insert_query, (lab_id, device_id, timestamp, human_count))
        conn.commit()

        cursor.close()
        conn.close()
        print(f"Inserted into MySQL: {lab_id}, {device_id}, {timestamp}, {human_count}")

    except mysql.connector.Error as e:
        print(f"Error inserting into MySQL: {e}")

# Process and send batch with parallelism
def process_and_send(batch_df, batch_id):
    if batch_df.count() > 0:
        # Convert DataFrame to list of rows for parallel processing
        rows = batch_df.collect()

        # Process rows in parallel using ThreadPoolExecutor
        def process_row(row):
            human_count = get_human_count(row['image_data'])
            if human_count is None:
                human_count = 0

            # Send results to Kafka and update MySQL
            send_to_kafka(row['lab_id'], row['device_id'], row['timestamp'], human_count)
            update_mysql(row['lab_id'], row['device_id'], row['timestamp'], human_count)

        # Use ThreadPoolExecutor for parallel processing
        with ThreadPoolExecutor(max_workers=8) as executor:  # Set workers to number of cores
            executor.map(process_row, rows)

        print(f"Batch {batch_id}: Processed and sent to Kafka/MySQL.")

# Stream query with 10-second trigger and parallel batch processing
query = filtered_df.writeStream \
    .foreachBatch(process_and_send) \
    .trigger(processingTime="10 seconds") \
    .outputMode("append") \
    .start()

# Await termination
query.awaitTermination()
