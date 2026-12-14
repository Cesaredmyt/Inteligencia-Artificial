"""
Prueba el modelo ya entrenado (riesgo.h5) con un video. No vuelve a entrenar.
Es el mismo codigo de la celda de tiempo real de CNNriesgo.ipynb, pero predice 1 de cada
CADA fotogramas (el nombre se queda en pantalla entre una prediccion y otra).

Uso (desde esta carpeta):
    python probar_video.py                      (lista los videos y se elige por numero)
    python probar_video.py ruta_del_video.mp4
    python probar_video.py 0                    (camara)
Salir con la tecla q.
"""
import os
import sys
import cv2 as cv
import numpy as np
from tensorflow.keras.models import load_model

AQUI = os.path.dirname(os.path.abspath(__file__))

if len(sys.argv) < 2:
    # sin argumento: muestra los videos de la carpeta "videos" para elegir por numero
    lista = []
    for raiz, carpetas, archivos in os.walk(os.path.join(AQUI, "videos")):
        for archivo in archivos:
            if archivo.lower().endswith((".mp4", ".avi", ".mov", ".mkv")):
                lista.append(os.path.join(raiz, archivo))
    if not lista:
        sys.exit("No hay videos en la carpeta 'videos'.")
    lista.sort()
    for i, ruta in enumerate(lista):
        print(i + 1, "-", os.path.basename(ruta))
    opcion = input("Numero del video: ").strip()
    if not opcion.isdigit() or not 1 <= int(opcion) <= len(lista):
        sys.exit("Numero no valido.")
    sys.argv.append(lista[int(opcion) - 1])
FUENTE = 0 if sys.argv[1] == "0" else sys.argv[1]

modelo = load_model(os.path.join(AQUI, "riesgo.h5"))
clases = open(os.path.join(AQUI, "riesgo_clases.txt"), encoding="utf8").read().split("\n")

captura = cv.VideoCapture(FUENTE)
if not captura.isOpened():
    sys.exit("No se pudo abrir el video: " + sys.argv[1])
CADA = 6          # se predice 1 de cada 6 fotogramas: la prediccion es lo lento y asi el video va casi a velocidad normal
n = 0
texto = ""
while True:
    ret, frame = captura.read()          # ret indica si se esta leyendo el video
    if not ret:
        break
    if n % CADA == 0:
        # toda la escena, mismo tamano y misma normalizacion del entrenamiento (RGB, /255)
        chica = cv.resize(frame, (28, 21), interpolation=cv.INTER_AREA)
        chica = cv.cvtColor(chica, cv.COLOR_BGR2RGB).astype('float32') / 255.
        prob = modelo.predict(chica.reshape(1, 21, 28, 3), verbose=0)[0]
        texto = "{} {:.0f}%".format(clases[int(np.argmax(prob))], 100 * prob.max())
    n += 1
    cv.putText(frame, texto, (10, 30), cv.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
    cv.imshow("Catastrofes", frame)
    if cv.waitKey(1) & 0xFF == ord('q'):
        break
captura.release()
cv.destroyAllWindows()
