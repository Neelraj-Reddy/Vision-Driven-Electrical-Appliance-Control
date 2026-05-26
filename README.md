# Vision Driven Electrical Appliance Control

An IoT and computer-vision project for lab occupancy monitoring and appliance automation. The repository is split into two cooperating parts:

- Part A handles device-side control on Raspberry Pi using socket messages and GPIO output.
- Part B handles video ingestion, distributed stream processing, YOLOv8 person detection, and persistence for analytics.

In a real deployment, these two parts can support the project goal of translating live CCTV occupancy analytics into hardware actions. The current codebase provides the detection pipeline and the control endpoint, but the final integration step that connects analytics results directly to appliance commands should be treated as a small orchestration layer or adapter service.

## Project Definition

The target system is a distributed, closed-loop setup that:

1. Captures live CCTV frames from a camera or video source.
2. Streams frames through Apache Kafka.
3. Processes frames with Spark Structured Streaming and YOLOv8.
4. Stores telemetry in HDFS and MySQL for historical analysis.
5. Converts occupancy results into physical control commands on a Raspberry Pi.
6. Switches appliances such as fans or lights based on detected occupancy.

This repository is a strong prototype for that workflow, especially for demonstration and lab-scale deployment.

## Can This Repository Support the Full System?

Yes, with one important caveat.

The repository already contains the main building blocks needed for the project definition:

- Part B provides the streaming analytics side: Kafka, Spark, YOLOv8, HDFS, and MySQL.
- Part A provides the edge-control side: a socket server that produces detection decisions and a Raspberry Pi client that can drive GPIO pins.

What is not fully present in the code is a direct, production-style bridge between the analytics output in Part B and the Raspberry Pi control logic in Part A. In practice, that bridge can be implemented by:

- publishing occupancy results to a control topic or socket endpoint,
- adding a small service that translates `human_count` or occupancy state into appliance commands,
- or wiring the Part B output into the Part A client protocol.

So the answer is: the project can achieve the stated definition in a real system, but the current code should be considered a working foundation rather than a fully integrated closed-loop product.

## Repository Layout

### Part A - Raspberry Pi and IoT setup

- `server.py` - YOLO-based detection server using sockets.
- `video_server.py` - video-frame detection server.
- `client.py` - basic client for receiving detection messages.
- `client_success.py` - Raspberry Pi GPIO client for appliance control.
- `person_detection.py` - standalone YOLO detection script.
- `videotest.py` - local video detection experiment.
- `person_detection.ipynb`, `video_server.ipynb`, `success_server.ipynb` - notebook variants.
- `yolov5s.pt`, `yolov8n.pt`, `yolov8s.pt` - model weights.

### Part B - Kafka and Data Streaming setup

- `producer.ipynb` - captures webcam frames and publishes them to Kafka.
- `consumer.ipynb` - consumes frames and stores JSON data in HDFS.
- `spark_streaming.py` - Spark Structured Streaming job with YOLOv8 inference.
- `last.py` - alternate Spark streaming implementation.
- `result_consumer.ipynb` - reads processed occupancy results.
- `gen.py` - sample data generation for MySQL.
- `output.txt` - example output logs.
- `yolov8n.pt`, `yolov8s.pt` - model weights.

## System Architecture

```text
Live CCTV / Webcam
    -> Kafka producer
    -> Kafka topic: video-stream
    -> Kafka consumer
    -> HDFS JSON landing zone
    -> Spark Structured Streaming
    -> YOLOv8 person detection
    -> occupancy result
    -> Kafka topic: results
    -> MySQL human_counts table
    -> Raspberry Pi control bridge
    -> GPIO outputs / relays / appliances
```

## Technology Stack

- Python
- OpenCV
- Ultralytics YOLOv8
- Apache Kafka
- Apache Spark Structured Streaming
- HDFS
- MySQL
- Raspberry Pi GPIO
- Socket programming

## Suggested Deployment Model

For a real system, the cleanest deployment is:

1. Camera or CCTV feed publishes frames to Kafka.
2. Spark and YOLOv8 compute occupancy or person count.
3. The result is written to Kafka and MySQL.
4. A lightweight control service reads the occupancy result.
5. The control service sends a command to the Raspberry Pi client.
6. The Raspberry Pi client switches the correct appliance relay or GPIO pin.

This keeps analytics separate from actuation and makes the system easier to scale and debug.

## Setup Requirements

### Software

- Python 3.8 or later
- Apache Kafka and Zookeeper
- Apache Spark
- Hadoop HDFS
- MySQL Server
- Ultralytics and OpenCV dependencies
- Raspberry Pi OS with GPIO support for Part A client execution

### Hardware

- CCTV camera or webcam source
- Raspberry Pi for edge control
- Relay module, fan, bulb, or other appliance load

## Python Dependencies

Example package installation:

```bash
pip install opencv-python torch pillow kafka-python numpy pyspark ultralytics mysql-connector-python hdfs
```

If you plan to run the notebook workflow, also install Jupyter:

```bash
pip install notebook
```

## How to Run

### Part B: Analytics Pipeline

1. Start Kafka, Zookeeper, HDFS, Spark, and MySQL.
2. Create the Kafka topics used by the notebooks and scripts.
3. Run the Kafka producer notebook to publish frames.
4. Run the consumer notebook to write JSON frames into HDFS.
5. Start the Spark job:

```bash
python "Part B - Kafka and Data Streaming setup/spark_streaming.py"
```

6. Read live output with the result consumer notebook.

### Part A: Device Control

1. Run the socket server or video-based detection server.
2. Start the Raspberry Pi client on the device that controls GPIO.
3. Verify the message format matches between server and client.
4. Connect relay outputs or appliance circuits to the configured GPIO pins.

Example:

```bash
python "Part A - Raspberry PI and IOT setup/server.py"
python "Part A - Raspberry PI and IOT setup/client_success.py"
```

## Notes on the Current Code

- Part A currently demonstrates appliance control logic through socket messaging and GPIO output.
- Part B currently demonstrates the occupancy analytics pipeline and persistence layer.
- The current code uses placeholder IP addresses and local file paths in several scripts, so those values must be updated before real deployment.
- The two parts are best treated as complementary modules that should be connected through a small integration service or message bridge.

## Real-World Readiness

If you deploy both parts properly and add the missing bridge between analytics and actuation, the system can function as the project description states:

- real-time occupancy analytics from CCTV,
- distributed processing with Kafka and Spark,
- historical storage in HDFS and MySQL,
- and appliance automation through Raspberry Pi GPIO.

Without that bridge, the repository still works as a strong prototype, but not as a fully closed-loop production system.

## License

This project is provided for academic and demonstration use.