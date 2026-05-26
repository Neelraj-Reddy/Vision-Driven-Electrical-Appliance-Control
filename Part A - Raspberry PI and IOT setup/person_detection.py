import cv2
import torch

# Load the YOLOv5 model
model = torch.hub.load('ultralytics/yolov5', 'yolov5s', pretrained=True)

# Set the model to evaluation mode
model.eval()

# Load the image
image_path = 'test1.jpg'
image = cv2.imread(image_path)

# Perform human detection
results = model(image)

# Process the detection results
for result in results.xyxy[0]:
    # Check if the detected object is a person
    if result[-1] == 0:  # 0 is the class index for 'person'
        x1, y1, x2, y2 = map(int, result[:4])
        cv2.rectangle(image, (x1, y1), (x2, y2), (0, 255, 0), 2)

# Display the image with bounding boxes
cv2.imshow('Human Detection', image)
cv2.waitKey(0)
cv2.destroyAllWindows()