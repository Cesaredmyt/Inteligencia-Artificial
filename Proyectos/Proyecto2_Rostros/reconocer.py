"""
Reconocimiento de rostros en tiempo real con el modelo ya entrenado (rostros.h5).
Haar cascade DETECTA el rostro; la CNN dice QUIEN es. No vuelve a entrenar.

Uso (desde esta carpeta):
    python reconocer.py                      (camara)
    python reconocer.py ruta_del_video.mp4
Salir con la tecla q.
"""
import os
import sys
os.environ["TF_USE_LEGACY_KERAS"] = "1"
import cv2 as cv
import numpy as np
from tensorflow.keras.models import load_model

AQUI = os.path.dirname(os.path.abspath(__file__))
if not hasattr(cv, "CascadeClassifier"):
    sys.exit("Esta version de OpenCV (" + cv.__version__ + ") no trae CascadeClassifier (Haar).\n"
             "Se necesita OpenCV 4:  pip install \"opencv-python<5\"")

modelo = load_model(os.path.join(AQUI, "rostros.h5"))
personas = open(os.path.join(AQUI, "rostros_clases.txt"), encoding="utf8").read().split("\n")
cascade = cv.CascadeClassifier(os.path.join(AQUI, "haarcascade_frontalface_alt.xml"))
if cascade.empty():
    sys.exit("No se pudo cargar haarcascade_frontalface_alt.xml")
FUENTE = 0 if len(sys.argv) < 2 or sys.argv[1] == "0" else sys.argv[1]

# --- ciclo de tiempo real (es el mismo de la ultima celda del notebook) ---
captura = cv.VideoCapture(FUENTE)
if not captura.isOpened():
    print("No se pudo abrir la camara o el video:", FUENTE)
while captura.isOpened():
    ret, frame = captura.read()          # ret indica si se esta leyendo el video
    if not ret:
        break
    gris = cv.cvtColor(frame, cv.COLOR_BGR2GRAY)
    for (x, y, w, h) in cascade.detectMultiScale(gris, 1.3, 3):    # 1. Haar detecta
        # 2. recorte igual que en el dataset: rostro a 100 x 100 y luego a 28 x 28, /255
        rostro = cv.resize(gris[y:y + h, x:x + w], (100, 100), interpolation=cv.INTER_CUBIC)
        chica = cv.resize(rostro, (28, 28), interpolation=cv.INTER_AREA).astype('float32') / 255.
        prob = modelo.predict(chica.reshape(1, 28, 28, 1), verbose=0)[0]    # 3. la CNN reconoce
        texto = "{} {:.0f}%".format(personas[int(np.argmax(prob))], 100 * prob.max())
        cv.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv.putText(frame, texto, (x, y - 10), cv.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
    cv.imshow("Rostros", frame)
    if cv.waitKey(1) & 0xFF == ord('q'):
        break
captura.release()
cv.destroyAllWindows()
