import os
import urllib.request
import sys

def download_model():
    model_dir = "models"
    model_path = os.path.join(model_dir, "yolov8s.onnx")
    url = "https://huggingface.co/Kalray/yolov8/resolve/main/yolov8s.onnx"
    
    if not os.path.exists(model_dir):
        os.makedirs(model_dir)
        print(f"Created directory: {model_dir}")
        
    if os.path.exists(model_path):
        print(f"Model already exists at {model_path} ({os.path.getsize(model_path) / (1024*1024):.2f} MB). Skipping download.")
        return
        
    print(f"Downloading YOLOv8s ONNX model from {url}...")
    
    def report_hook(block_num, block_size, total_size):
        read_so_far = block_num * block_size
        if total_size > 0:
            percent = read_so_far * 1e2 / total_size
            s = f"\rProgress: {percent:5.1f}% [{read_so_far / (1024*1024):.2f} / {total_size / (1024*1024):.2f} MB]"
            sys.stdout.write(s)
            sys.stdout.flush()
        else:
            sys.stdout.write(f"\rProgress: {read_so_far / (1024*1024):.2f} MB")
            sys.stdout.flush()
            
    try:
        urllib.request.urlretrieve(url, model_path, reporthook=report_hook)
        print("\nDownload complete! Saved model to", model_path)
    except Exception as e:
        print("\nError downloading the model:", e)
        # Try a fallback download URL if any, or raise error
        print("Please check your internet connection or download the file manually and place it in the models/ directory.")
        sys.exit(1)

if __name__ == "__main__":
    download_model()
