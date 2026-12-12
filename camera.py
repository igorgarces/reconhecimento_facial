"""Captura uma foto da webcam, com uma prévia ao vivo."""
import cv2
from PIL import Image


def capturar():
    camera = cv2.VideoCapture(0)
    titulo = "Camera - ESPACO: fotografar | ESC: cancelar"
    try:
        if not camera.isOpened():
            raise RuntimeError("Não consegui abrir a câmera. Confira a conexão e as permissões.")
        cv2.namedWindow(titulo, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(titulo, 800, 600)
        while True:
            ok, quadro = camera.read()
            if not ok:
                raise RuntimeError("Não consegui receber imagem da câmera.")
            cv2.imshow(titulo, quadro)
            tecla = cv2.waitKey(20) & 0xFF
            if tecla == 32:
                return Image.fromarray(cv2.cvtColor(quadro, cv2.COLOR_BGR2RGB))
            if tecla == 27 or cv2.getWindowProperty(titulo, cv2.WND_PROP_VISIBLE) < 1:
                return None
    finally:
        camera.release()
        cv2.destroyAllWindows()
