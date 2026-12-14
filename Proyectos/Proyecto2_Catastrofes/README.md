# Proyecto 2 - Reconocer catástrofes con una CNN

Una red neuronal convolucional (CNN) que mira **toda la escena** de una imagen o video y dice cuál de estas 5 catástrofes ve: incendio, inundación, terremoto, tornado o tsunami.

## Probar con un video
Doble clic en `probar.bat`: muestra los videos de la carpeta `videos` y se elige uno por número. También se puede arrastrar un video encima. `probar_sin_nombre.bat` abre directo `videos\sin nombre.mp4`. Se cierra con la tecla **q**.
Para la cámara: `python probar_video.py 0`.
Instalar antes: `pip install -r requirements.txt`.

## Cómo funciona
1. **Dataset:** salió de videos, un fotograma cada 30 para que las imágenes sean distintas entre sí. Cada imagen se achica a 28 x 21 en color. Hay 48,333 imágenes: 10,000 de cada clase y 8,333 de tsunami (en `Datasetlocal/`, una carpeta por clase; **no se sube a GitHub** por el peso, se vuelve a sacar de los videos).
2. **Red:** una sola capa `Conv2D` (32 filtros de 3 x 3), `LeakyReLU`, `MaxPooling2D`, `Dropout`, `Flatten`, una capa `Dense` de 32 y la salida con `softmax` de 5 clases. Se entrena con `SGD`, aprendizaje 0.1, 80 épocas.
3. **Entrenar:** se hace una sola vez en `CNNriesgo.ipynb` y se guarda en `riesgo.h5`. Después solo se carga, no se vuelve a entrenar.
4. **Tiempo real:** `probar_video.py` toma cada fotograma, lo achica a 28 x 21, lo normaliza (/255) y le pregunta a la red. Muestra la clase y el porcentaje.

## Resultado
En el 20 % de imágenes que se apartó para probar, el notebook da **83.9 %** de acierto.
Esa prueba es optimista, porque hay fotogramas casi iguales del mismo video en entrenamiento y en prueba. En videos nuevos baja, y el tsunami y el terremoto son los que más se confunden.

## Archivos
| Archivo | Para qué |
|---|---|
| `CNNriesgo.ipynb` | Lee el dataset, entrena, guarda el modelo y lo evalúa |
| `riesgo.h5`, `riesgo_clases.txt` | Modelo entrenado y nombres de las clases |
| `probar_video.py`, `probar.bat`, `probar_sin_nombre.bat` | Prueban el modelo con video o cámara |
| `Datasetlocal/` | Las imágenes de entrenamiento (solo en la computadora, no en GitHub) |
| `imagenes_prueba/` | Una imagen por clase para probar el notebook |
| `videos/` | Videos para probar en tiempo real (solo en la computadora, no en GitHub) |
| `requirements.txt` | Librerías |
