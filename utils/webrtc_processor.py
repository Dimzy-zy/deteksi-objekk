import av
import time
import cv2

class YOLOVideoProcessor:
    def __init__(self, detector):
        self.detector = detector
        self.prev_time = time.time()
        self.fps = 0.0

    def recv(self, frame: av.VideoFrame) -> av.VideoFrame:
        """
        WebRTC frame callback. Processes the input frame, performs detection,
        and overlays the results (bounding boxes, labels, FPS, connection state).
        """
        # Convert frame to BGR format for OpenCV and YOLO
        img_bgr = frame.to_ndarray(format="bgr24")
        
        # Calculate FPS
        curr_time = time.time()
        time_diff = curr_time - self.prev_time
        self.prev_time = curr_time
        if time_diff > 0:
            current_fps = 1.0 / time_diff
            if self.fps == 0.0:
                self.fps = current_fps
            else:
                self.fps = 0.9 * self.fps + 0.1 * current_fps
                
        # Perform detection with downsized input (320x320) for real-time speed on CPU
        detections = self.detector.detect(img_bgr, input_size=320)
        
        # Draw detections
        annotated_bgr = self.detector.draw(img_bgr, detections)
        
        # Draw FPS overlay (White text with Navy outline/shadow for high visibility)
        fps_text = f"FPS: {self.fps:.1f}"
        # Text shadow
        cv2.putText(
            annotated_bgr,
            fps_text,
            (17, 37),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (44, 53, 71), # Navy shadow
            2,
            cv2.LINE_AA
        )
        # Main text
        cv2.putText(
            annotated_bgr,
            fps_text,
            (15, 35),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.7,
            (247, 243, 236), # Light cream text
            2,
            cv2.LINE_AA
        )
        
        # Connection status overlay (Active badge in top-right)
        h, w = img_bgr.shape[:2]
        # Status shadow
        cv2.putText(
            annotated_bgr,
            "LIVE",
            (w - 78, 32),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (44, 53, 71),
            2,
            cv2.LINE_AA
        )
        # Status text
        cv2.putText(
            annotated_bgr,
            "LIVE",
            (w - 80, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.5,
            (0, 230, 0), # Bright green
            2,
            cv2.LINE_AA
        )
        # Active green circle
        cv2.circle(annotated_bgr, (w - 20, 25), 6, (44, 53, 71), 2)
        cv2.circle(annotated_bgr, (w - 20, 25), 4, (0, 230, 0), -1)
        
        return av.VideoFrame.from_ndarray(annotated_bgr, format="bgr24")
