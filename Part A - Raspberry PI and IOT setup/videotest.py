# import socket

# HOST = '11.12.34.65'  # Replace with the actual server's IP address if needed
# PORT = 65432        # Port to listen on (can be any unused port)

# def send_message_to_clients(message, clients):
#     for client in clients:
#         try:
#             client.sendall(f"SERVER: {message}".encode("utf-8"))
#         except ConnectionError as e:
#             print(f'Error sending to client: {e}')
#             clients.remove(client)  # Remove disconnected client

# with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#     s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Allow reuse of the port
#     s.bind((HOST, PORT))
#     s.listen()
#     print(f'Server listening on {HOST}:{PORT}')
    
#     connected_clients = []  # List to store connected client sockets

#     while True:
#         try:
#             conn, addr = s.accept()
#             print(f'Connected by {addr}')
#             connected_clients.append(conn)  # Add client to connected list
            
#             while True:
#                 # Get server message from user input
#                 server_message = input("Server: ")
                
#                 if server_message == "!DISCONNECT":
#                     break  # Server disconnect command
                
#                 # Send server message to all connected clients
#                 send_message_to_clients(server_message, connected_clients)
                
#         except (KeyboardInterrupt, SystemExit):
#             print("Server shutting down...")
#             # Close connected client sockets (optional)
#             for conn in connected_clients:
#                 conn.close()
#             break

# print("Server closed.")




# import socket
# import cv2
# import torch
# model = torch.hub.load('ultralytics/yolov5', 'yolov5s', pretrained=True)

# HOST = '11.12.34.65'  # Replace with the actual server's IP address if needed
# PORT = 65432  # Port to listen on (can be any unused port)

# def send_message_to_clients(message, clients):
#     for client in clients:
#         try:
#             client.sendall(f"YOLO Prediction: {message}".encode("utf-8"))
#         except ConnectionError as e:
#             print(f'Error sending to client: {e}')
#             clients.remove(client)  # Remove disconnected client

# def perform_yolo_prediction(image):
#     image_path = '2.jpg'
#     image = cv2.imread(image_path)

#     results = model(image)

#     person_detected=False
#     count=0
#     for box in results.xyxy[0]:
#         if int(box[-1]) == 0:
#             person_detected=True
#             count+=1

#     return f"{person_detected}"

# with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
#     s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Allow reuse of the port
#     s.bind((HOST, PORT))
#     s.listen()
#     print(f'Server listening on {HOST}:{PORT}')

#     connected_clients = []  # List to store connected client sockets

#     while True:
#         try:
#             conn, addr = s.accept()
#             print(f'Connected by {addr}')
#             connected_clients.append(conn)  # Add client to connected list

#             while True:
#                 # Perform YOLO prediction on an image
#                 image = cv2.imread("1.jpg")  # Load image from file (replace "image.jpg" with your image path)
#                 prediction_result = perform_yolo_prediction(image)

#                 # Send YOLO prediction result to all connected clients
#                 send_message_to_clients(prediction_result, connected_clients)

#         except (KeyboardInterrupt, SystemExit):
#             print("Server shutting down...")
#             # Close connected client sockets (optional)
#             for conn in connected_clients:
#                 conn.close()
#             break

# print("Server closed.")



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

# def perform_yolo_prediction(image):
#     # Your YOLO prediction logic here
#     results = model(image)

#     person_detected = False
#     count = 0
#     for box in results.xyxy[0]:
#         if int(box[-1]) == 0:
#             person_detected = True
#             count += 1

#     return f"{person_detected}"
#             # import cv2

# # Define function to process video and detect persons
def detect_persons(video_path):
    cap = cv2.VideoCapture(video_path)
    frame_count = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    fps = cap.get(cv2.CAP_PROP_FPS)
    interval = int(fps * 5)  # Extract one frame per 5 seconds

    frame_number = 0
    while True:
        ret, frame = cap.read()
        if not ret:
            break

        # Process frame every 'interval' frames
        if frame_number % interval == 0:
            # Convert frame to PIL image
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            pil_image = Image.fromarray(frame_rgb)

            # Run inference
            results = model(pil_image)

            # Filter results for 'person' class
            person_results = results.pred[0][results.pred[0][:, 5] == 0]  # 'person' class is labeled as 0 by default

            # Print the count of detected persons
            # print("Persons detected in frame {} of video {}: {}".format(frame_number, video_path, len(person_results)))
            print(len(person_results))
            if(len(person_results)>0):
                return 'True'
            else:
                return 'False'

        frame_number += 1

    cap.release()

# video_paths = [r"E:\4th sem\IOC-IOT\pro works\WhatsApp Video 2024-04-01 at 15.47.34_d5763465.mp4",r"E:\4th sem\IOC-IOT\pro works\WhatsApp Video 2024-04-01 at 15.47.34_d5763465.mp4",r"E:\4th sem\IOC-IOT\pro works\WhatsApp Video 2024-04-01 at 15.47.34_d5763465.mp4",r"E:\4th sem\IOC-IOT\pro works\WhatsApp Video 2024-04-01 at 15.47.34_d5763465.mp4"]
# # intervals = [0, 2, 4, 6]  # Intervals for each video
# # Process videos sequentially
# for video_path in video_paths:
#     detect_persons(video_path)

with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)  # Allow reuse of the port
    s.bind((HOST, PORT))
    s.listen()
    print(f'Server listening on {HOST}:{PORT}')

    connected_clients = []  # List to store connected client sockets

    
        try:
            # conn, addr = s.accept()
            # print(f'Connected by {addr}')
            # connected_clients.append(conn)  # Add client to connected list

            # while True:
            #     # Perform YOLO prediction on an image
            #     # image = cv2.imread("1.jpg")  # Load image from file (replace "image.jpg" with your image path)
            #     # prediction_result = perform_yolo_prediction(image)

            #     # video_paths = ["/content/oonsd.mp4","/content/oonsd.mp4","/content/oonsd.mp4","//content/oonsd.mp4"]
            #     # intervals = [0, 2, 4, 6]  # Intervals for each video
            #     # # Process videos sequentially
            #     # for video_path in video_paths:
            #     #     prediction_result=detect_persons(video_path)
            #     # # Send YOLO prediction result to all connected clients
            for i in range(3):
                video_paths = ["fan1-neel.mp4","fan2-empty.mp4","fan3-deepak.mp4"]
                intervals = [0+i,2+i,3+i]  # Intervals for each video
    # Process videos sequentially
                for i in range(len(video_paths)):
                    prediction_result=detect_persons(video_paths[i])
                    print(prediction_result+" "+str(i))
                    # send_message_to_clients(prediction_result+" "+ str(i+5), connected_clients)
                # Wait for 5 seconds before making the next prediction
                    time.sleep(5)

        except (KeyboardInterrupt, SystemExit):
            print("Server shutting down...")
            # Close connected client sockets (optional)
            for conn in connected_clients:
                conn.close()
            break

print("Server closed.")
