import socket
import cv2
import torch
import time
from PIL import Image

# Load YOLO model
model = torch.hub.load('ultralytics/yolov5', 'yolov5s', pretrained=True)

HOST = '11.12.34.65'  # Replace with the actual server's IP address if needed
PORT = 65432  # Port to listen on (can be any unused port)

def send_message_to_clients(message, clients):
    for client in clients:
        try:
            client.sendall(f"YOLO Prediction: {message}".encode("utf-8"))
        except ConnectionError as e:
            print(f'Error sending to client: {e}')
            clients.remove(client)  # Remove disconnected client

def perform_yolo_prediction(image):
    results = model(image)

    person_detected = False
    count = 0
    for box in results.xyxy[0]:
        if int(box[-1]) == 0:
            person_detected = True
            count += 1

    return f"{person_detected}"



with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Allow reuse of the port
    s.bind((HOST, PORT))
    s.listen()
    print(f'Server listening on {HOST}:{PORT}')

    connected_clients = []  # List to store connected client sockets

    while True:
        try:
            conn, addr = s.accept()
            print(f'Connected by {addr}')
            connected_clients.append(conn)  # Add client to connected list

            while True:
                # Perform YOLO prediction on an image
                image = cv2.imread("1.jpg")  # Load image from file (replace "image.jpg" with your image path)
                prediction_result = perform_yolo_prediction(image)


                send_message_to_clients(prediction_result, connected_clients)

                # Wait for 5 seconds before making the next prediction
                time.sleep(5)

        except (KeyboardInterrupt, SystemExit):
            print("Server shutting down...")
            # Close connected client sockets (optional)
            for conn in connected_clients:
                conn.close()
            break

print("Server closed.")
