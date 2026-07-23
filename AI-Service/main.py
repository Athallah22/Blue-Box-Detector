import logging
import cv2
import numpy as np
import uvicorn
from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

# ==========================================
# 1. CONFIGURATION & SCHEMAS
# ==========================================
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

class DetectionConfig:
    """Konfigurasi parameter Computer Vision agar tidak ada 'Magic Numbers' di dalam kode."""
    THRESH_MIN: int = 150
    THRESH_MAX: int = 255
    MIN_BOX_AREA: int = 300
    MAX_BOX_RATIO: float = 0.8
    
    HSV_LOWER_BLUE: np.ndarray = np.array([80, 50, 50])
    HSV_UPPER_BLUE: np.ndarray = np.array([130, 255, 255])
    MIN_BLUE_PIXELS: int = 50
    IOU_THRESHOLD: float = 0.5

class DetectionResponse(BaseModel):
    """Schema Pydantic untuk standarisasi output JSON dan dokumentasi otomatis (Swagger)."""
    inside_box: int = Field(..., description="Jumlah kotak biru di dalam area kotak utama")
    outside_box: int = Field(..., description="Jumlah kotak biru di luar area kotak utama")
    total: int = Field(..., description="Total kotak biru yang terdeteksi")

# ==========================================
# 2. CORE SERVICE (COMPUTER VISION)
# ==========================================
class BlueBoxDetector:
    """Service class yang merangkum seluruh logika Computer Vision (Separation of Concerns)."""
    
    def __init__(self, config: DetectionConfig = DetectionConfig()):
        self.config = config

    def _check_overlap(self, bb1: tuple, bb2: tuple) -> bool:
        """Mengecek apakah dua bounding box tumpang tindih berdasarkan Intersection over Minimum Area."""
        x_left, y_top = max(bb1[0], bb2[0]), max(bb1[1], bb2[1])
        x_right, y_bottom = min(bb1[0]+bb1[2], bb2[0]+bb2[2]), min(bb1[1]+bb1[3], bb2[1]+bb2[3])

        if x_right < x_left or y_bottom < y_top:
            return False

        intersection_area = (x_right - x_left) * (y_bottom - y_top)
        min_area = min(bb1[2] * bb1[3], bb2[2] * bb2[3])
        
        if min_area == 0:
            return False
            
        return (intersection_area / float(min_area)) > self.config.IOU_THRESHOLD

    def process_image(self, img_bgr: np.ndarray) -> dict:
        """Memproses matriks gambar dan mengembalikan hasil kalkulasi."""
        gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)
        _, thresh = cv2.threshold(gray, self.config.THRESH_MIN, self.config.THRESH_MAX, cv2.THRESH_BINARY_INV)
        
        contours, _ = cv2.findContours(thresh, cv2.RETR_LIST, cv2.CHAIN_APPROX_SIMPLE)
        
        if not contours:
            raise ValueError("Garis batas (outline) hitam tidak ditemukan pada gambar.")

        contours = sorted(contours, key=cv2.contourArea, reverse=True)
        main_box_contour = contours[0]
        main_box_area = cv2.contourArea(main_box_contour)

        hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
        blue_mask = cv2.inRange(hsv, self.config.HSV_LOWER_BLUE, self.config.HSV_UPPER_BLUE)

        valid_boxes_contours = []
        used_rects = []
        
        for cnt in contours[1:]:
            area = cv2.contourArea(cnt)
            if area < self.config.MIN_BOX_AREA or area > main_box_area * self.config.MAX_BOX_RATIO:
                continue
                
            x, y, w, h = cv2.boundingRect(cnt)
            current_rect = (x, y, w, h)
            
            is_duplicate = any(self._check_overlap(current_rect, rect) for rect in used_rects)
            if is_duplicate:
                continue

            cnt_mask = np.zeros_like(gray)
            cv2.drawContours(cnt_mask, [cnt], -1, 255, -1)
            blue_inside = cv2.bitwise_and(blue_mask, blue_mask, mask=cnt_mask)
            
            if cv2.countNonZero(blue_inside) > self.config.MIN_BLUE_PIXELS:
                valid_boxes_contours.append(cnt)
                used_rects.append(current_rect)

        inside_count, outside_count = 0, 0
        
        for box_cnt in valid_boxes_contours:
            is_completely_inside = True
            for point in box_cnt:
                pt = (float(point[0][0]), float(point[0][1]))
                dist = cv2.pointPolygonTest(main_box_contour, pt, False)
                if dist < 0: 
                    is_completely_inside = False
                    break
                    
            if is_completely_inside:
                inside_count += 1
            else:
                outside_count += 1

        return {
            "inside_box": inside_count,
            "outside_box": outside_count,
            "total": inside_count + outside_count
        }

# ==========================================
# 3. FASTAPI ROUTER
# ==========================================
app = FastAPI(
    title="Blue Box API",
    description="Microservice Computer Vision untuk mendeteksi posisi kotak biru.",
    version="1.0.0"
)

@app.get("/", tags=["Health Check"])
async def root():
    """
    Endpoint utama untuk mengecek status server.
    """
    return {
        "status": "Active",
        "service": "Blue Box API",
        "version": "1.0.0",
        "message": "Sistem berjalan dengan normal. Silakan kunjungi /docs untuk melihat dokumentasi API."
    }

detector_service = BlueBoxDetector()

@app.post("/analyze", response_model=DetectionResponse, summary="Analyze Blue Box Image")
async def analyze_image(file: UploadFile = File(...)):
    """
    Endpoint untuk menerima gambar dan mengembalikan perhitungan posisi kotak biru.
    Berjalan secara non-blocking menggunakan eksekusi threadpool.
    """
    try:
        if file.content_type not in ["image/jpeg", "image/png", "image/jpg"]:
            raise HTTPException(status_code=415, detail="Unsupported media type. Harap unggah JPEG atau PNG.")

        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img_bgr = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img_bgr is None:
            raise HTTPException(status_code=400, detail="Data gambar corrupt atau format tidak valid.")

        result = await run_in_threadpool(detector_service.process_image, img_bgr)
        
        logger.info(f"Analisis sukses: {result}")
        return result

    except ValueError as ve:
        logger.warning(f"Validation Error: {ve}")
        raise HTTPException(status_code=400, detail=str(ve))
    except Exception as e:
        logger.error(f"Internal Server Error: {e}")
        raise HTTPException(status_code=500, detail="Terjadi kesalahan internal pada server.")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)