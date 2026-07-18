import cv2
import numpy as np
import onnxruntime as ort
import os

COCO_CLASSES = [
    "person", "bicycle", "car", "motorcycle", "airplane", "bus", "train", "truck", "boat", "traffic light",
    "fire hydrant", "stop sign", "parking meter", "bench", "bird", "cat", "dog", "horse", "sheep", "cow",
    "elephant", "bear", "zebra", "giraffe", "backpack", "umbrella", "handbag", "tie", "suitcase", "frisbee",
    "skis", "snowboard", "sports ball", "kite", "baseball bat", "baseball glove", "skateboard", "surfboard", "tennis racket", "bottle",
    "wine glass", "cup", "fork", "knife", "spoon", "bowl", "banana", "apple", "sandwich", "orange",
    "broccoli", "carrot", "hot dog", "pizza", "donut", "cake", "chair", "couch", "potted plant", "bed",
    "dining table", "toilet", "tv", "laptop", "mouse", "remote", "keyboard", "cell phone", "microwave", "oven",
    "toaster", "sink", "refrigerator", "book", "clock", "vase", "scissors", "teddy bear", "hair drier", "toothbrush"
]

VEHICLE_IDS = {1, 2, 3, 4, 5, 6, 7, 8}
ANIMAL_IDS = {14, 15, 16, 17, 18, 19, 20, 21, 22, 23}

def get_color(class_id):
    """
    Returns BGR color based on class categories, aligned with the Navy & Coklat Muda theme.
    """
    if class_id == 0:
        return (160, 191, 216)  # #D8BFA0 - Coklat Hangat/Creamy (Person)
    elif class_id in VEHICLE_IDS:
        return (120, 90, 74)    # #4A5A78 - Navy (Vehicles)
    elif class_id in ANIMAL_IDS:
        return (120, 168, 200)  # #C8A878 - Coklat Muda/Tan (Animals)
    else:
        return (145, 110, 92)   # #5C6E91 - Navy Muda (Others)

class YOLOv8Detector:
    def __init__(self, model_path="models/yolov8s.onnx"):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model file not found at {model_path}. Please run setup_model.py first.")
        
        # Load ONNX session
        self.session = ort.InferenceSession(model_path, providers=['CPUExecutionProvider'])
        
        # Get model details
        self.input_name = self.session.get_inputs()[0].name
        self.output_name = self.session.get_outputs()[0].name
        
        # Default thresholds
        self.conf_threshold = 0.35
        self.iou_threshold = 0.45

    def apply_clahe(self, image):
        """
        Enhance image contrast using CLAHE (Contrast Limited Adaptive Histogram Equalization)
        to improve object detection in poor lighting.
        """
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l, a, b = cv2.split(lab)
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        cl = clahe.apply(l)
        limg = cv2.merge((cl, a, b))
        return cv2.cvtColor(limg, cv2.COLOR_LAB2BGR)

    def detect(self, image, input_size=640):
        """
        Runs object detection on the image.
        Returns a list of dictionaries: [{"box": [x, y, w, h], "class_id": id, "class_name": name, "score": score}]
        """
        img_h, img_w = image.shape[:2]
        
        # Intermediate downsampling for performance if input_size != 640
        if input_size != 640:
            processing_image = cv2.resize(image, (input_size, input_size))
        else:
            processing_image = image
            
        # Preprocessing: contrast adjustment
        enhanced_image = self.apply_clahe(processing_image)
        
        # Final resize to model's expected 640x640 shape
        if input_size != 640:
            enhanced_image = cv2.resize(enhanced_image, (640, 640))
            
        # Preprocessing: normalize and create blob
        # cv2.dnn.blobFromImage handles color swap (BGR->RGB), scaling (1/255.0)
        blob = cv2.dnn.blobFromImage(
            enhanced_image, 
            scalefactor=1.0/255.0, 
            size=(640, 640), 
            mean=[0, 0, 0], 
            swapRB=True, 
            crop=False
        )
        
        # Run model session
        outputs = self.session.run([self.output_name], {self.input_name: blob})
        predictions = outputs[0]  # shape: [1, 84, 8400]
        
        # Postprocessing: parse predictions
        # Transpose output to [8400, 84] for easier iteration
        predictions = np.transpose(predictions[0])
        
        boxes = []
        scores = []
        class_ids = []
        
        # Since the model always processes a 640x640 blob, scale back from 640.0
        scale_x = img_w / 640.0
        scale_y = img_h / 640.0
        
        for row in predictions:
            classes_scores = row[4:]
            max_score = np.max(classes_scores)
            
            if max_score >= self.conf_threshold:
                class_id = np.argmax(classes_scores)
                
                # Coords are x_center, y_center, width, height relative to 640x640
                x_c, y_c, w, h = row[0], row[1], row[2], row[3]
                
                # Convert to left, top, width, height and scale to original size
                left = int((x_c - 0.5 * w) * scale_x)
                top = int((y_c - 0.5 * h) * scale_y)
                width = int(w * scale_x)
                height = int(h * scale_y)
                
                boxes.append([left, top, width, height])
                scores.append(float(max_score))
                class_ids.append(int(class_id))
                
        # Non-Maximum Suppression (NMS)
        indices = cv2.dnn.NMSBoxes(boxes, scores, self.conf_threshold, self.iou_threshold)
        
        results = []
        if len(indices) > 0:
            for idx in np.array(indices).flatten():
                results.append({
                    "box": boxes[idx],
                    "class_id": class_ids[idx],
                    "class_name": COCO_CLASSES[class_ids[idx]],
                    "score": scores[idx]
                })
                
        return results

    def draw(self, image, detections):
        """
        Draws bounding boxes and labels on the image.
        """
        annotated_image = image.copy()
        for det in detections:
            x, y, w, h = det["box"]
            class_id = det["class_id"]
            class_name = det["class_name"]
            score = det["score"]
            
            color = get_color(class_id)
            label = f"{class_name} {score:.2f}"
            
            # Draw bounding box
            cv2.rectangle(annotated_image, (x, y), (x + w, y + h), color, 2)
            
            # Text background badge
            (text_w, text_h), baseline = cv2.getTextSize(label, cv2.FONT_HERSHEY_SIMPLEX, 0.5, 1)
            # Make sure badge is drawn inside image boundaries
            badge_y = max(y, text_h + 5)
            cv2.rectangle(
                annotated_image, 
                (x, badge_y - text_h - 5), 
                (x + text_w + 10, badge_y + baseline), 
                color, 
                -1
            )
            
            # Draw text
            # We use white text for navy/dark-brown badges, and dark text for lighter cream badges
            text_color = (255, 255, 255) if class_id in VEHICLE_IDS or class_id not in {0, 14, 15, 16, 17, 18, 19, 20, 21, 22, 23} else (44, 53, 71)
            cv2.putText(
                annotated_image, 
                label, 
                (x + 5, badge_y - 2), 
                cv2.FONT_HERSHEY_SIMPLEX, 
                0.5, 
                text_color, 
                1, 
                cv2.LINE_AA
            )
            
        return annotated_image
