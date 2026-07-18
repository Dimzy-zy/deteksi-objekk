import av
import cv2
import os
import streamlit as st
import numpy as np
import time

def process_video_file(video_path, output_path, detector, progress_callback=None, frame_skip=3):
    """
    Processes video frame-by-frame, applying YOLOv8 detection and encoding as an HTML5-playable H.264 MP4.
    """
    # Open PyAV containers
    input_container = av.open(video_path)
    input_stream = input_container.streams.video[0]
    
    # Get metadata
    width = input_stream.width
    height = input_stream.height
    
    # Determine FPS safely
    fps_val = input_stream.average_rate
    if fps_val is None or float(fps_val) == 0:
        fps = 25.0
    else:
        fps = float(fps_val)
        
    total_frames = input_stream.frames
    if total_frames is None or total_frames == 0:
        # Fallback: count frames or estimate
        total_frames = int(input_stream.duration * fps / input_stream.time_base.denominator) if input_stream.duration else 100
        
    # Open output container for writing
    output_container = av.open(output_path, mode='w', format='mp4')
    output_stream = output_container.add_stream('h264', rate=int(fps))
    output_stream.width = width
    output_stream.height = height
    output_stream.pix_fmt = 'yuv420p'
    
    # Add preset and crf to optimize H.264 speed and quality
    output_stream.options = {
        'preset': 'medium',
        'crf': '23'
    }
    
    frame_idx = 0
    last_detections = []
    video_summary = {}
    
    start_time = time.time()
    
    # Decode input frames
    for frame in input_container.decode(video=0):
        # Convert PyAV frame to BGR numpy array
        img_bgr = frame.to_ndarray(format='bgr24')
        
        # Frame sampling: Run inference only on every N-th frame
        if frame_idx % frame_skip == 0:
            # We can use slightly lower resolution for video to speed up CPU processing, e.g. 480x480
            detections = detector.detect(img_bgr, input_size=480)
            last_detections = detections
            
            # Aggregate detection stats
            for det in detections:
                name = det["class_name"]
                video_summary[name] = video_summary.get(name, 0) + 1
        else:
            detections = last_detections
            
        # Draw detections
        annotated_bgr = detector.draw(img_bgr, detections)
        
        # Convert BGR back to RGB for PyAV
        annotated_rgb = cv2.cvtColor(annotated_bgr, cv2.COLOR_BGR2RGB)
        
        # Write to output
        out_frame = av.VideoFrame.from_ndarray(annotated_rgb, format='rgb24')
        out_frame.pts = frame.pts
        out_frame.time_base = frame.time_base
        
        for packet in output_stream.encode(out_frame):
            output_container.mux(packet)
            
        frame_idx += 1
        
        # Update streamlit progress
        if progress_callback and total_frames:
            progress_percent = min(frame_idx / total_frames, 1.0)
            progress_callback(progress_percent, frame_idx, total_frames)
            
    # Flush remaining packets
    for packet in output_stream.encode():
        output_container.mux(packet)
        
    # Close containers
    input_container.close()
    output_container.close()
    
    duration = time.time() - start_time
    
    return duration, video_summary
