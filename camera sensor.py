import cv2
import dlib
import numpy as np
import pygame
import time
from scipy.spatial import distance as dist
import threading

class DrowsinessDetector:
    def __init__(self):
        # Inisialisasi pygame untuk suara
        pygame.mixer.init()
        
        # Load alarm sound (buat file suara atau gunakan default)
        try:
            self.alarm_sound = pygame.mixer.Sound("alarm.wav")
        except:
            print("File alarm.wav tidak ditemukan, menggunakan suara default")
            # Buat suara sederhana jika file tidak ada
            self.create_default_sound()
        
        # Inisialisasi detector wajah dan landmark
        self.detector = dlib.get_frontal_face_detector()
        self.predictor = dlib.shape_predictor("shape_predictor_68_face_landmarks.dat")
        
        # Parameter untuk deteksi kantuk
        self.EYE_AR_THRESH = 0.25  # Threshold untuk mata tertutup
        self.EYE_AR_CONSEC_FRAMES = 20  # Jumlah frame berturut-turut mata tertutup
        
        # Counter untuk mata tertutup
        self.eye_closed_counter = 0
        self.alarm_active = False
        self.shutdown_timer = None
        
    def create_default_sound(self):
        # Buat suara sederhana menggunakan pygame
        sample_rate = 44100
        duration = 1.0  # seconds
        frequency = 440  # Hz
        
        samples = np.array([4096 * np.sin(2.0 * np.pi * frequency * x / sample_rate)
                           for x in range(0, int(sample_rate * duration))]).astype(np.int16)
        samples = np.stack((samples, samples), axis=1)
        
        self.alarm_sound = pygame.sound.Sound(buffer=samples)
    
    def eye_aspect_ratio(self, eye):
        # Hitung rasio aspek mata (EAR)
        A = dist.euclidean(eye[1], eye[5])
        B = dist.euclidean(eye[2], eye[4])
        C = dist.euclidean(eye[0], eye[3])
        ear = (A + B) / (2.0 * C)
        return ear
    
    def get_eye_points(self, landmarks, eye_indices):
        # Dapatkan koordinat titik-titik mata
        points = []
        for i in eye_indices:
            point = (landmarks.part(i).x, landmarks.part(i).y)
            points.append(point)
        return np.array(points)
    
    def play_warning(self):
        # Mainkan suara peringatan
        if not self.alarm_active:
            self.alarm_active = True
            self.alarm_sound.play()
            print("Anda tertidur, mobil akan berhenti dalam waktu 1 menit")
            
            # Set timer untuk simulasi penghentian mobil
            self.shutdown_timer = threading.Timer(60.0, self.simulate_shutdown)
            self.shutdown_timer.start()
    
    def stop_warning(self):
        # Hentikan suara peringatan
        if self.alarm_active:
            self.alarm_active = False
            self.alarm_sound.stop()
            
            # Batalkan timer jika ada
            if self.shutdown_timer:
                self.shutdown_timer.cancel()
                self.shutdown_timer = None
    
    def simulate_shutdown(self):
        print("Mobil berhenti otomatis!")
        # Di sini Anda bisa menambahkan kode untuk mengontrol mobil
    
    def run_detection(self):
        # Buka kamera
        cap = cv2.VideoCapture(0)
        
        # Indeks untuk mata kiri dan kanan (dalam model 68-point)
        LEFT_EYE_INDICES = list(range(36, 42))
        RIGHT_EYE_INDICES = list(range(42, 48))
        
        print("Tekan 'q' untuk keluar dari program")
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Konversi ke grayscale untuk deteksi wajah
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            
            # Deteksi wajah
            faces = self.detector(gray, 0)
            
            eyes_closed = False
            
            for face in faces:
                # Dapatkan landmark wajah
                landmarks = self.predictor(gray, face)
                
                # Dapatkan titik-titik mata
                left_eye = self.get_eye_points(landmarks, LEFT_EYE_INDICES)
                right_eye = self.get_eye_points(landmarks, RIGHT_EYE_INDICES)
                
                # Hitung rasio aspek mata
                left_ear = self.eye_aspect_ratio(left_eye)
                right_ear = self.eye_aspect_ratio(right_eye)
                
                # Rata-rata rasio aspek kedua mata
                ear = (left_ear + right_ear) / 2.0
                
                # Gambar kontur mata
                left_eye_hull = cv2.convexHull(left_eye)
                right_eye_hull = cv2.convexHull(right_eye)
                cv2.drawContours(frame, [left_eye_hull], -1, (0, 255, 0), 1)
                cv2.drawContours(frame, [right_eye_hull], -1, (0, 255, 0), 1)
                
                # Deteksi mata tertutup
                if ear < self.EYE_AR_THRESH:
                    self.eye_closed_counter += 1
                    
                    if self.eye_closed_counter >= self.EYE_AR_CONSEC_FRAMES:
                        eyes_closed = True
                        cv2.putText(frame, "MATA TERTUTUP!", (10, 30),
                                   cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
                        self.play_warning()
                else:
                    self.eye_closed_counter = 0
                    eyes_closed = False
                    self.stop_warning()
                
                # Tampilkan EAR value
                cv2.putText(frame, f"EAR: {ear:.2f}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 0, 0), 2)
                
                # Tampilkan status
                status = "MATA TERTUTUP" if eyes_closed else "MATA TERBUKA"
                color = (0, 0, 255) if eyes_closed else (0, 255, 0)
                cv2.putText(frame, f"Status: {status}", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2)
            
            # Tampilkan frame
            cv2.imshow("Drowsiness Detection", frame)
            
            # Keluar dengan menekan 'q'
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        # Bersihkan
        cap.release()
        cv2.destroyAllWindows()
        self.stop_warning()

# Jalankan program
if __name__ == "__main__":
    detector = DrowsinessDetector()
    detector.run_detection()