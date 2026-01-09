import cv2
import numpy as np
from ultralytics import YOLO
import winsound
import os

# --- AYARLAR ---
VIDEO_FILENAME = "video.mp4"       
OUTPUT_VIDEO = "security_log.mp4"
MODEL_PATH = "yolov8n.pt"
ALARM_ENABLED = True
LOOP_VIDEO = False

# --- DOSYA YOLU GARANTİLEME (PATH FIX) ---
# Kodun çalıştığı klasörü bul
base_dir = os.path.dirname(os.path.abspath(__file__))
video_path = os.path.join(base_dir, VIDEO_FILENAME)
model_path = os.path.join(base_dir, MODEL_PATH)

print(f"[BILGI] Video aranıyor: {video_path}")

# --- MODEL YÜKLEME ---
if os.path.exists(model_path):
    model = YOLO(model_path)
else:
    print("[UYARI] Model bulunamadı, indiriliyor...")
    model = YOLO("yolov8n.pt")

# --- VİDEO KAYNAĞINI AÇ ---
if os.path.exists(video_path):
    cap = cv2.VideoCapture(video_path)
    print("[BASARILI] Video dosyası açıldı.")
else:
    print(f"[HATA] Video bulunamadı! Yol: {video_path}")
    print("[BILGI] Webcam deneniyor...")
    cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)

# Video Özellikleri
width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
fps = int(cap.get(cv2.CAP_PROP_FPS))
if fps == 0: fps = 30

# Video Kaydedici
fourcc = cv2.VideoWriter_fourcc(*'mp4v')
out = cv2.VideoWriter(OUTPUT_VIDEO, fourcc, fps, (width, height))
recording_active = False

# Mouse Ayarları
zone_points = []
def mouse_callback(event, x, y, flags, param):
    if event == cv2.EVENT_LBUTTONDOWN:
        if len(zone_points) < 4:
            zone_points.append((x, y))
            print(f"[BILGI] Nokta Eklendi: {x}, {y}")

cv2.namedWindow("AI Security Monitor")
cv2.setMouseCallback("AI Security Monitor", mouse_callback)

print("---------------------------------------------------------------")
print("[ADIM 1] Video DURDURULDU. Lütfen 4 nokta koy.")
print("[ADIM 2] 4. noktayı koyduğunda sistem başlayacak.")
print("---------------------------------------------------------------")

# --- İLK KAREYİ AL (DURDURMA İÇİN) ---
ret, first_frame = cap.read()

# EĞER İLK KARE OKUNAMAZSA PROGRAMI GÜVENLİ KAPAT
if not ret or first_frame is None:
    print("\n❌ KRİTİK HATA: Video dosyası bozuk veya okunamıyor!")
    print("Lütfen 'video.mp4' dosyasının klasörde olduğundan ve çalıştığından emin ol.")
    cap.release()
    exit()

while True:
    # --- FAZ 1: KURULUM (VİDEO OYNAMAZ) ---
    if len(zone_points) < 4:
        # Hep aynı kareyi (first_frame) göster
        frame = first_frame.copy()
        
        cv2.putText(frame, "KURULUM MODU: 4 Nokta Sec (Video Durdu)", (20, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
        
        for point in zone_points:
            cv2.circle(frame, point, 6, (0, 0, 255), -1)
        
        if len(zone_points) > 1:
            cv2.polylines(frame, [np.array(zone_points)], False, (0,0,255), 2)

        cv2.imshow("AI Security Monitor", frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
        continue 

    # --- FAZ 2: İZLEME (VİDEO AKMAYA BAŞLAR) ---
    if not recording_active:
        print(f"[BILGI] Alan Cizildi! Sistem AKTIF & Kayit Basladi... 🔴")
        recording_active = True

    # Yeni kare oku
    ret, frame = cap.read()
    
    if not ret:
        if LOOP_VIDEO:
            cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
            continue
        else:
            print("[BILGI] Video Bitti.")
            # Video bitince son kareyi dondur
            if frame is None: # Son kare boşsa bir öncekini kullanmak gerekir ama basitçe çıkalım
                 break
            
            cv2.putText(frame, "VIDEO BITTI - Cikmak icin Q bas", (50, 300), 
                        cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 255), 3)
            cv2.imshow("AI Security Monitor", frame)
            if cv2.waitKey(0) & 0xFF == ord('q'):
                break
            break

    zone_array = np.array([zone_points], np.int32)
    
    # AI Detection
    results = model(frame, verbose=False, classes=0)
    intrusion_detected = False
    
    for result in results:
        boxes = result.boxes.xywh.cpu().numpy()
        for box in boxes:
            x, y, w, h = box
            feet_x, feet_y = int(x), int(y + (h / 2))
            
            check = cv2.pointPolygonTest(zone_array, (feet_x, feet_y), False)
            
            if check >= 0:
                intrusion_detected = True
                x1, y1 = int(x - w/2), int(y - h/2)
                x2, y2 = int(x + w/2), int(y + h/2)
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 0, 255), 3)
                cv2.putText(frame, "INTRUDER", (x1, y1 - 10), 
                            cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)

    # Visualization
    overlay = frame.copy()
    
    if intrusion_detected:
        cv2.fillPoly(overlay, zone_array, (0, 0, 255))
        cv2.addWeighted(overlay, 0.4, frame, 0.6, 0, frame)
        cv2.putText(frame, "SECURITY BREACH DETECTED!", (50, 100), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
        if ALARM_ENABLED: winsound.Beep(1000, 50) 
    else:
        cv2.fillPoly(overlay, zone_array, (0, 255, 0))
        cv2.addWeighted(overlay, 0.3, frame, 0.7, 0, frame)
        cv2.putText(frame, "AREA SECURE", (30, 50), 
                    cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)

    cv2.polylines(frame, zone_array, True, (255, 255, 255), 2)
    cv2.circle(frame, (width - 40, 40), 10, (0, 0, 255), -1)
    cv2.putText(frame, "REC", (width - 85, 45), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0,0,255), 2)

    out.write(frame)
    
    display_frame = cv2.resize(frame, (1024, 600))
    cv2.imshow("AI Security Monitor", display_frame)

    if cv2.waitKey(1) & 0xFF == ord('q'):
        break

cap.release()
out.release()
cv2.destroyAllWindows()
print(f"[BASARILI] Kayıt tamamlandı: {OUTPUT_VIDEO}")