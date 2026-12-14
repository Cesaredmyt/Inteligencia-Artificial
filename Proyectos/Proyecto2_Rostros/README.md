# Proyecto 2 - Reconocer personas por su rostro (Haar + CNN)

La cámara detecta una cara y una red neuronal convolucional (CNN) dice de quién es. Son dos pasos y cada uno hace una sola cosa:
1. **Haar cascade** solo **encuentra** dónde está la cara. No sabe quién es.
2. **La CNN** recibe ese recorte y dice **quién es**. Conoce a 6 personas: cesare, joseT, kike, pau, tony y vegueta.

## Probar con la cámara o un video
Doble clic en `probar.bat` (cámara) o arrastrar un video encima. Se cierra con la tecla **q**.
Instalar antes: `pip install -r requirements.txt`. Hace falta `opencv-python` versión 4, porque la 5 ya no trae `CascadeClassifier`.

## Cómo funciona
1. **Dataset:** recortes de rostros ya sin el rectángulo verde, en `Datasetlocal/` (una carpeta por persona; **no se sube a GitHub** por el peso y porque son fotos de personas). Todas las imágenes son de 28 x 28 en escala de grises. Hay 15,695 en total, entre 2,000 y 3,488 por persona.
2. **Red:** una sola capa `Conv2D` (32 filtros de 3 x 3), `LeakyReLU`, `MaxPooling2D`, `Dropout`, `Flatten`, una capa `Dense` de 32 y la salida con `softmax` de 6 clases. Se entrena con `SGD`, aprendizaje 0.2, 20 épocas.
3. **Entrenar:** una sola vez en `CNNrostros.ipynb`; el modelo queda en `rostros.h5`.
4. **Tiempo real:** `reconocer.py` convierte cada fotograma a gris, Haar encuentra las caras, cada cara se recorta y se achica a 28 x 28 y la CNN dice el nombre.

## Resultado
En el 20 % de imágenes apartado para probar, el notebook da **99.7 %**.
Ese número es muy optimista: las fotos salen de videos, así que hay muchas casi iguales en entrenamiento y en prueba. La prueba real es la cámara con la luz y el fondo del momento.

## Limitaciones
- La red siempre contesta una de las 6 personas. Si aparece alguien que no está, igual le pone un nombre.
- Las fotos de cada persona vienen de pocas sesiones. Con otra luz o cámara puede fallar más.

## Archivos
| Archivo | Para qué |
|---|---|
| `CNNrostros.ipynb` | Lee el dataset, entrena, guarda y evalúa |
| `rostros.h5`, `rostros_clases.txt` | Modelo entrenado y nombres en el orden de las etiquetas |
| `reconocer.py`, `probar.bat` | Cámara o video en tiempo real |
| `haarcascade_frontalface_alt.xml` | Detector de rostros |
| `Datasetlocal/` | Imágenes de entrenamiento (solo en la computadora, no en GitHub) |
| `requirements.txt` | Librerías |
