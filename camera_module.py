import cv2
import time

class CameraController:
    def __init__(self, camera_index=0):
        self.cap = cv2.VideoCapture(camera_index)
        if not self.cap.isOpened():
            raise ValueError("Não foi possível abrir a webcam.")
        
        # Configurar resolução se necessário (opcional)
        # self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        # self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

    def get_frame(self):
        """Lê um frame da câmera e o retorna em formato RGB."""
        ret, frame = self.cap.read()
        if not ret:
            return None
        
        # Inverter horizontalmente para dar efeito de espelho (mais natural)
        frame = cv2.flip(frame, 1)
        
        # Converter de BGR (padrão OpenCV) para RGB (usado pelo Pillow/Tkinter)
        frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        return frame_rgb

    def release(self):
        """Libera o recurso da câmera."""
        if self.cap.isOpened():
            self.cap.release()
