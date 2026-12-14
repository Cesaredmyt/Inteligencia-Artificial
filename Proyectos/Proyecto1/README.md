# Proyecto 1 - Juego de esquivar con red neuronal y árbol de decisión

Un muñeco empieza en el centro y tiene que esquivar 2 pelotas que rebotan y un círculo rojo que lo persigue. Primero juegas tú y el juego guarda lo que haces; con eso se entrenan dos modelos que luego juegan solos.

## Cómo correrlo
```
pip install pygame scikit-learn matplotlib
python juego.py
```
La carpeta `assets/` tiene las imágenes y debe quedar junto a `juego.py`.

## Teclas del menú
| Tecla | Qué hace |
|---|---|
| M | Jugar manual (borra los datos anteriores) |
| L | Cargar `datos_esquivar.csv` |
| C | Guardar los datos en `datos_esquivar.csv` |
| T | Entrenar la red neuronal y el árbol |
| R / D | Elegir con cuál juega solo: red (R) o árbol (D) |
| A | Jugar en automático |
| G / H | Gráfica 2D / 3D de los datos |
| F | Pantalla completa |
| Q | Salir |

Al jugar: flechas o WASD para moverte, ESC o P para volver al menú.

## Cómo funciona
1. **Datos:** en cada cuadro del modo manual se guarda la distancia de cada pelota al muñeco, hacia dónde va cada pelota, la distancia del perseguidor, la posición del muñeco y la acción que tomaste (0 a 8: quieto o una de las 8 direcciones).
2. **Entradas y salida:** las entradas son las distancias, velocidades y posición. La respuesta es la acción; por eso `move_dx`, `move_dy` y `accion` no se usan como entradas.
3. **Entrenamiento:** los datos se parten 80 % entrenar y 20 % probar, y se entrenan dos modelos con lo mismo:
   - **Red neuronal multicapa** (`MLPClassifier`, 2 capas de 16 neuronas). Los datos se escalan antes.
   - **Árbol de decisión** (`DecisionTreeClassifier`, profundidad máxima 15 y mínimo 30 filas por hoja para que no memorice).
4. **Modo automático:** en cada cuadro se arman las mismas variables, el modelo elegido contesta una acción y el muñeco la hace. El menú muestra cuántos golpes lleva cada modelo para compararlos.
5. **Gráficas:** G y H dibujan la posición de la pelota respecto al muñeco, con color según la acción, para ver si los datos sirven.

## Archivos
| Archivo | Para qué |
|---|---|
| `juego.py` | El juego, los datos y los dos modelos |
| `assets/` | Imágenes y sonidos del juego |
| `datos_esquivar.csv` | Datos que ya se juntaron jugando (58,676 filas) |

## Ventajas y desventajas
| | Red neuronal | Árbol de decisión |
|---|---|---|
| Ventajas | Aprende relaciones que no son rectas; maneja bien muchas entradas | Fácil de entender (son preguntas sí/no); no necesita escalar; se entrena rápido |
| Desventajas | Más difícil de explicar; hay que escalar los datos y probar cuántas capas y neuronas | Si crece sin límite memoriza los datos; un cambio pequeño en los datos cambia todo el árbol |

El árbol no tiene épocas, pesos ni función de activación: se arma analizando el dataset de una vez. Si el dataset cambia, el árbol cambia.
