# Proyecto 3 - Estilo de Minecraft con LoRA sobre Stable Diffusion

Se le enseña a un modelo que genera imágenes (Stable Diffusion 1.5) a dibujar con el estilo de capturas de Minecraft, sin volver a entrenarlo completo. Para eso se usa **LoRA**: un archivo pequeño con los cambios que se suma al modelo base.

## Cómo funciona
1. **Dataset:** 18 imágenes de arte de Minecraft en `dataset/`. Cada una tiene una descripción en `dataset/metadata.jsonl` que empieza con `minecraft game art,`. Esa frase es la que activa el estilo.
2. **Entrenamiento:** DreamBooth + LoRA con `diffusers`, rank 8, 200 pasos, aprendizaje 1e-4, en una GPU de 4 GB. Todo está en `notebooks/ft_imagen_lora_minecraft_local.ipynb`.
3. **Prueba:** el mismo prompt se genera dos veces, con el modelo base (A) y con el modelo base más el LoRA (B), y se comparan en `resultados/`.

## Resultado
El LoRA aprendió el aspecto de captura del juego (vista en primera persona, texturas de bloques) sin copiar las imágenes del dataset. No siempre se ve más bonito que el modelo base, que sale más limpio y de caricatura. Limitaciones:
- Necesita la palabra `minecraft` en el prompt.
- Con solo 18 imágenes sigue las escenas nuevas de forma parcial, y casi no respeta la hora del día porque el dataset es casi todo de día.

El primer intento (26 imágenes, 1000 pasos) salió borroso porque aprendió la mala calidad de las capturas. Se quitaron las más borrosas y se paró en el paso 200. El proceso y la tabla de evaluación están en `REPORTE.md`.

## Archivos
| Archivo | Para qué |
|---|---|
| `REPORTE.md` | Qué se hizo, qué falló y la tabla de evaluación |
| `notebooks/` | El entrenamiento y las pruebas, ya ejecutados |
| `dataset/` | Las 18 imágenes y sus descripciones |
| `resultados/` | Comparaciones modelo base contra base + LoRA |

## Lo que no está en el repositorio
Pesan mucho y se pueden volver a bajar o generar: el modelo base de Stable Diffusion (`modelo_base/`) y los pesos del LoRA (`modelo_lora/`).

## Nota sobre derechos
Las imágenes son de Minecraft (Mojang / Microsoft) y se usan solo con fines académicos.
