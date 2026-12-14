# Reporte — Proyecto 3: LoRA de imágenes con arte de Minecraft

Fine-tuning Text-to-Image + LoRA sobre Stable Diffusion 1.5 con **18 recortes** de arte de Minecraft (Wikimedia Commons, CC BY 3.0) y un caption distinto por imagen que empieza con `minecraft game art, `.

| Dato | Valor |
|---|---|
| GPU | NVIDIA GeForce RTX 3050 Ti Laptop (4 GB), `cuda: True` |
| Entrenamiento entregado | rank 8, **200 pasos**, lr 1e-4 constante, batch 1 × acumulación 4, `snr_gamma=5`, `random_flip`, fp16, seed 42 |
| Imágenes vistas | 200 × 4 = 800 ≈ 44 épocas (800 / 18) |
| Comparación A/B | mismo prompt y 30 pasos. A = modelo base con seed 42; B = base + LoRA, a veces una imagen elegida a ojo de una rejilla de 3 seeds (1, 2 o 3); ver la nota bajo la tabla |

## Cómo llegué a esta versión
1. **Primer intento (v1):** 26 imágenes, rank 8 y 1000 pasos. Las imágenes salían borrosas y apagadas, peores que las del modelo base. Medí la nitidez (varianza del Laplaciano, más alto = más nítido): dataset 320, modelo base 723, LoRA v1 561. El LoRA aprendió la borrosidad de mis capturas (cuadros de video comprimidos y recortes de origen chico) y 1000 pasos eran demasiado (≈154 épocas).
2. **Segundo intento (v2):** quité las 8 imágenes más borrosas o de origen muy chico (quedaron 18), bajé a 400 pasos, y añadí `snr_gamma=5` y `random_flip`. Guardé un checkpoint cada 100 pasos.
3. **Elección del punto:** el v2 de 400 pasos tiene nitidez 1757, pero buena parte es ruido (manchas de mosaico y estructuras raras). El **paso 200** da nitidez 805 (similar a la del base) y escenas coherentes, así que entrego ese.

## Tabla de evaluación
Imágenes en `resultados/`: el océano en la raíz y los demás prompts en `comparacion_2/` y `comparacion_3/`, con la seed de cada imagen escrita en el resumen. Las rejillas completas de 3 seeds están en la carpeta de extras y dentro del notebook ejecutado.

| Prompt | Dominio (¿se ve Minecraft?) | Fidelidad al prompt | Diversidad entre 3 seeds | ¿Sobreajuste? |
|---|---|---|---|---|
| `…a frozen ocean with white ice cliffs…` (parecido al dataset) | ✅ planos de hielo y acantilado de bloques | ✅ hielo, mar y montaña; aparece un objeto amarillo sin sentido | — (solo seed 42) | No |
| `…a village at sunset with wooden houses` (nuevo) | ✅ casas de madera de bloques | ⚠️ casas sí; una seed deja un fragmento de barra de objetos (HUD) en una esquina | ✅ tres aldeas distintas | No |
| `…a dark cave with glowing lava` (nuevo) | ✅ piedra con textura | ✅ lava y brasas en la cueva | ✅ | No |
| `…a desert temple at night under the stars` (nuevo) | ✅ pirámides de arena | ⚠️ templo sí; la noche y las estrellas no | ✅ | No |

**Nota sobre las seeds:** en la aldea, el templo, la taiga, la jungla y la montaña, la imagen B es una de las 3 de la rejilla (seeds 1, 2 o 3) que elegí a ojo por verse mejor; el océano y las dos cuevas quedan con seed 42. A sigue en seed 42, así que en esas comparaciones A y B no comparten seed: no es una comparación controlada y las B elegidas son mejores que el promedio. Las imágenes con seed 42 para A y B de los mismos prompts están archivadas en extras.

**Conclusión:** el LoRA aprendió el estilo de capturas del juego (primera persona, texturas de bloques) sin copiar el dataset, y la versión final es más nítida que la primera y comparable al modelo base. No es claramente más bonita que el base (que sale más limpia y cartoon), pero se parece más a una captura real. Limitaciones: depende de la palabra `minecraft` en el prompt (sin ella, el estilo no se impone), con 18 imágenes la fidelidad a escenas nuevas es parcial y casi no respeta la hora del día, porque el dataset es casi todo de día.

## Ética
Uso arte y capturas de Minecraft (Mojang / Microsoft) solo con fines académicos, con la licencia y el autor de cada imagen en `dataset/fuentes.csv`. No redistribuyo los pesos del LoRA ni las imágenes, y no uso caras ni marcas ajenas sin permiso.
