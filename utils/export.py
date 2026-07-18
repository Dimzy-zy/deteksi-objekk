import pandas as pd
import json

def get_detection_summary_df(detections):
    """
    Aggregates detections and returns a pandas DataFrame with counts and average confidence scores.
    """
    if not detections:
        return pd.DataFrame(columns=["Objek", "Jumlah", "Rata-rata Confidence"])
        
    counts = {}
    conf_sums = {}
    
    for det in detections:
        name = det["class_name"]
        score = det["score"]
        
        counts[name] = counts.get(name, 0) + 1
        conf_sums[name] = conf_sums.get(name, 0.0) + score
        
    summary_data = []
    for name, count in counts.items():
        avg_conf = conf_sums[name] / count
        summary_data.append({
            "Objek": name,
            "Jumlah": count,
            "Rata-rata Confidence": f"{avg_conf:.2%}"
        })
        
    return pd.DataFrame(summary_data).sort_values(by="Jumlah", ascending=False)

def export_to_csv(detections):
    """
    Converts list of detections directly to a CSV string.
    """
    if not detections:
        return ""
    
    # Flat list of detections
    data = []
    for idx, det in enumerate(detections):
        x, y, w, h = det["box"]
        data.append({
            "ID": idx + 1,
            "Kelas": det["class_name"],
            "Confidence": round(det["score"], 4),
            "X_Min": x,
            "Y_Min": y,
            "Width": w,
            "Height": h
        })
        
    df = pd.DataFrame(data)
    return df.to_csv(index=False)

def export_to_json(detections):
    """
    Converts list of detections to a JSON string.
    """
    return json.dumps(detections, indent=4)
