# Smart Campus Occupancy Analytics Pipeline
## Hadoop + Kafka + Spark Streaming + YOLOv8

**Project Type:** Real-time video analytics pipeline  
**Use Case:** Detect and count people in lab camera feeds, then stream/store results for monitoring and analysis.

---

## Table of Contents
1. [Project Overview](#1-project-overview)
2. [What This Project Does](#2-what-this-project-does)
3. [System Architecture](#3-system-architecture)
4. [Technology Stack](#4-technology-stack)
5. [Repository Structure](#5-repository-structure)
6. [Execution Flow](#6-execution-flow)
7. [Setup and Installation](#7-setup-and-installation)
8. [How to Run](#8-how-to-run)
9. [Data Format](#9-data-format)
10. [Output and Validation](#10-output-and-validation)
11. [Known Issues and Notes](#11-known-issues-and-notes)
12. [Future Enhancements](#12-future-enhancements)

---

## 1. Project Overview

This project implements an end-to-end real-time stream processing pipeline for human detection in classroom/lab environments. Frames from a camera are published to Kafka, converted to JSON and stored in HDFS, processed by Spark Structured Streaming, and passed through a YOLOv8 model to estimate human count.

The final results are:
- published to a Kafka topic (`results`) for live subscribers,
- persisted in MySQL for historical analysis.

This is useful for smart campus applications such as occupancy tracking, lab utilization analysis, and crowd monitoring.

---

## 2. What This Project Does

At a high level, the pipeline performs the following:

1. Captures webcam frames in near real-time.
2. Encodes each frame as Base64 and sends it to Kafka (`video-stream`).
3. Consumes `video-stream` messages and stores each frame as JSON in HDFS.
4. Spark Streaming reads JSON files from HDFS continuously.
5. YOLOv8 detects people in each frame and computes `human_count`.
6. Each detection result is:
   - sent to Kafka (`results` topic),
   - inserted into MySQL (`human_counts` table).

---

## 3. System Architecture

```text
Webcam
  -> Kafka Producer (producer.ipynb, topic: video-stream)
  -> Kafka Consumer (consumer.ipynb)
  -> HDFS JSON Store (/user/stream/jsons)
  -> Spark Structured Streaming (spark_streaming.py / last.py)
  -> YOLOv8 Inference (person class)
  -> Kafka Results Topic (results)
  -> MySQL Table (human_counts)
  -> Result Consumer (result_consumer.ipynb)
```

### Core Topics and Paths
- Kafka input topic: `video-stream`
- Kafka output topic: `results`
- HDFS directory: `/user/stream/jsons/`
- MySQL database: `hadoop`
- MySQL table: `human_counts`

---

## 4. Technology Stack

- Apache Kafka: real-time message transport
- HDFS: distributed storage for streamed JSON frames
- Apache Spark Structured Streaming: stream processing engine
- YOLOv8 (Ultralytics): person detection on image frames
- OpenCV: frame capture and image encoding/decoding
- MySQL: persistent storage for detection records
- Python / Jupyter Notebook: implementation and orchestration

---

## 5. Repository Structure

- `producer.ipynb`: Captures webcam frames and publishes to Kafka topic `video-stream`.
- `consumer.ipynb`: Consumes `video-stream`, wraps frames as JSON, stores files in HDFS.
- `spark_streaming.py`: Spark streaming job with YOLOv8 inference and Kafka/MySQL sinks.
- `last.py`: Alternate version of Spark streaming job (similar to `spark_streaming.py`).
- `result_consumer.ipynb`: Reads and prints messages from Kafka topic `results`.
- `gen.py`: Generates synthetic occupancy data and inserts into MySQL.
- `output.txt`: Sample output logs for inferred human counts.
- `local/`: Local sample media/image assets.
- `yolov8n.pt`, `yolov8s.pt`: YOLO model weights.

---

## 6. Execution Flow

### Stage A: Producer
- Opens default webcam (`cv2.VideoCapture(0)`).
- Encodes each frame to JPEG, then Base64.
- Sends payload to Kafka topic `video-stream` every few seconds.

### Stage B: HDFS Ingestion Consumer
- Subscribes to `video-stream`.
- Decodes image payload and validates frame.
- Creates JSON object with metadata + image data.
- Writes JSON files to HDFS path `/user/stream/jsons/`.

### Stage C: Stream Processing + Detection
- Spark monitors HDFS JSON path as a stream source.
- YOLOv8 runs inference on each image.
- Person detections (COCO class id 0) are counted.
- Results are written to:
  - Kafka topic `results`
  - MySQL table `human_counts`

### Stage D: Results Subscriber
- `result_consumer.ipynb` listens to `results` and prints records for live monitoring.

---

## 7. Setup and Installation

## Prerequisites

Install and configure:
- Python 3.9+
- Java 8/11+ (for Spark/Hadoop)
- Apache Kafka + Zookeeper
- Hadoop (HDFS running locally)
- Apache Spark
- MySQL Server

## Python Dependencies

Install required packages:

```bash
pip install kafka-python opencv-python numpy pyspark ultralytics mysql-connector-python hdfs
```

If needed, install Jupyter:

```bash
pip install notebook
```

---

## 8. How to Run

Run components in this order:

1. Start infrastructure services:
   - Zookeeper
   - Kafka broker
   - HDFS namenode/datanode
   - MySQL server

2. Ensure Kafka topics exist:
   - `video-stream`
   - `results`

3. Start producer notebook:
   - Run `producer.ipynb` cell to stream webcam frames.

4. Start ingestion consumer notebook:
   - Run `consumer.ipynb` cell to save JSON files in HDFS.

5. Start Spark streaming job:

```bash
python spark_streaming.py
```

(or run `python last.py` if you prefer that variant)

6. Start results consumer notebook:
   - Run `result_consumer.ipynb` to view live human-count messages.

---

## 9. Data Format

### Incoming Kafka message (`video-stream`)

```json
{
  "lab_id": "lab_1",
  "device_id": "camera_01",
  "message_id": 123,
  "image": "<base64_jpeg_data>"
}
```

### HDFS JSON format

```json
{
  "lab_id": "lab_1",
  "device_id": "camera_01",
  "timestamp": "2026-05-10T10:30:45.123456",
  "image_data": "<base64_jpeg_data>"
}
```

### Result Kafka message (`results`)

```json
{
  "lab_id": "lab_1",
  "device_id": "camera_01",
  "timestamp": "2026-05-10T10:30:45.123456",
  "human_count": 5
}
```

---

## 10. Output and Validation

You can validate pipeline behavior in multiple ways:

- Kafka output stream:
  - Run `result_consumer.ipynb` and observe incoming detection messages.

- MySQL table records:

```sql
SELECT * FROM human_counts ORDER BY time_stamp DESC;
```

(or `timestamp` depending on which script version created the table)

- Logs:
  - `output.txt` contains sample detection logs and human counts.

---

## 11. Known Issues and Notes

- There are two similar Spark jobs (`spark_streaming.py` and `last.py`) with slight schema differences (`timestamp` vs `time_stamp`).
- Large Base64 payloads can increase Kafka message size and CPU usage.
- Frame decode failures may occur for malformed/incomplete messages; current code safely skips such frames.
- Current implementation opens/closes MySQL connection frequently; connection pooling can improve performance.

---

## 12. Future Enhancements

- Add confidence threshold filtering for YOLO detections.
- Batch MySQL inserts for higher throughput.
- Add dashboard (Grafana/Streamlit/React) for occupancy visualization.
- Add alerting when occupancy crosses thresholds.
- Add containerized deployment using Docker Compose.
- Add test suite and CI pipeline for reliability.

---

## Author

Neelraj R
Academic project for Hadoop/Big Data stream processing and computer vision integration.
