# Cuaderno de reproducción

Trabaja desde la raíz. Para restaurar las 9.501 rutas ejecuta `python restaurar.py todo` con Python 3.12. También puedes elegir app, mlflow o historial. El índice de paquetes enlaza cada ruta con la huella SHA-256 de su contenido. El programa comprueba cada fichero y se detiene si detecta cambios locales. Conserva juntas las dos partes de datos030. En Windows usa una ruta corta.

## Qué encontramos en cada etapa

| Carpeta tras restaurar | Contenido |
| --- | --- |
| helloworld | Dos cuadernos iniciales y detecciones exportadas |
| historial/ORDAGO_revision/ORData | Revisión de etiquetas, copias de control, 764 fotos de entrenamiento y 81 de validación |
| historial/ORDAGO_fotos_YOLO y ORDAGO_etiquetas_originales | Fotos propias y anotaciones iniciales |
| historial/ORDAGO_E1/E1 | E0.pt, entrenamiento en color y gris, reparto de fotos y evaluación en vídeo |
| historial/ORDAGO_Experimentos | Referencia de diez clases, E34 a E42, resultados por vídeo y primeras fusiones |
| historial/ORDAGO_experimentos | Resúmenes de vídeo y etiquetas de las manos |
| historial/Ordago_E43 y Ordago_E44 | Lector y orientación |
| historial/ORDAGO_E46 | Refuerzo con imágenes sintéticas y comparativa del candidato |
| historial/Ordago_evaluacion | Evaluación previa y datos etiquetados |
| ORDAGO_E48/02_Experimento | Ajuste E47, datos reales, recortes sintéticos, giros, comparativa y prueba de integración |
| ORDAGO_E48/01_App | Versión de entrega, motor, interfaz, modelos y pruebas |

Los cuadernos históricos conservan las rutas y dependencias de su etapa. Para E1 abre ORDAGO_E1.ipynb en Colab con GPU. Si solicita ORDAGO_E1.zip, ejecuta desde la raíz `python -m zipfile -c ORDAGO_E1.zip historial/ORDAGO_E1/E1` y sube ese archivo. Sigue el LEEME de cada etapa en un entorno separado. La colección incluye los experimentos conservados, sin garantizar que se pueda reentrenar cada versión intermedia de principio a fin.

## Vídeos y fuentes

[Inventario de los 14 vídeos](videos.csv) · [Conjunto inicial en Roboflow](https://app.roboflow.com/rainer-beato/cards-wltoo-4wcms/1)

Los MP4 permanecen en Drive con sus permisos originales. Descarga los cuatro del día 10 en una carpeta separada para la prueba E0. Desde historial/ORDAGO_E1/E1, con FFmpeg y Ultralytics 8.4.231, ejecuta `python videos/analizar.py RUTA_A_LOS_CUATRO_MP4 E0.pt`. Para los diez del día 14 consulta etiquetas.csv. El clip 120411 figura como REVISAR, por lo que hay nueve manos válidas.

## Comprobaciones

Con Python 3.12 se ejecutaron 40 pruebas, las tres fotos de demostración y la evaluación de 22 manos. [CSV de repetición](repeticion/app.csv) y [CSV original](../ORDAGO_E48/02_Experimento/trabajo/app.csv). Los tiempos dependen del equipo.

Al repetir el ajuste del lector, la época 18 dio 35/40 recortes reales y 409/480 aumentados. El original dio 35/40 y 410/480. El resultado de la última época no identifica por sí solo el mejor peso. [Curva repetida](repeticion/curva.csv) y [curva original](../ORDAGO_E48/02_Experimento/trabajo/curva.csv). Los 480 recortes proceden de variaciones de los 40 originales.

La validación de MLflow comprueba 331 registros de cinco experimentos y 255 archivos únicos. Para ver de dónde sale cada registro consulta [manifest.json](../mlflow/manifest.json).
