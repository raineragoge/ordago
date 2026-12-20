# ÓRDAGO · Historial experimental en MLflow

Paquete independiente de la aplicación E48. No modifica la aplicación ni ejecuta inferencias o entrenamientos. El importador registra los resultados conservados en los ZIP originales.

## Arranque en Windows con Docker Desktop (recomendado)

1. Descomprime todo el ZIP en una carpeta nueva.
2. Abre Docker Desktop en modo Linux.
3. Ejecuta `INICIAR.cmd`. El primer arranque requiere internet para instalar MLflow dentro del contenedor. No necesitas Python en el ordenador.
4. En la consola, espera a que aparezca `ORDAGO MLflow listo`. Si el navegador se abrió antes de que el servidor arrancase, recarga la página: http://127.0.0.1:5001.
5. En MLflow, abre **Experiments**. Selecciona `ORDAGO_05_Integracion` para mostrar el resultado de E45 frente a E47. Busca `E47 | app_E45` y `E47 | app_E47`; selecciona ambos y pulsa Compare. Las métricas `tasa_mano_exacta` y `tasa_valores` están expresadas como proporciones de 0 a 1. `manos_exactas` y `valores_correctos` son recuentos.
6. `PARAR.cmd` detiene el contenedor. La base SQLite y los artefactos quedan en `datos_mlflow`; no borres esa carpeta si quieres conservarlos. Un nuevo arranque omite los registros ya importados.

Alternativa si tienes Python 3.12 y su lanzador `py`: `INICIAR_PYTHON.cmd`. No ejecutes ambas opciones a la vez. El puerto 5001 evita el conflicto habitual con MLflow en 5000; si está ocupado, libéralo antes de iniciar. El servidor de Docker solo se publica en la interfaz local del PC.

## Qué contiene

Cinco experimentos: Cartas, Vídeo, Índices, Lectores e Integración. 331 registros de diversa naturaleza, no 331 entrenamientos. Los nombres, parámetros y etiquetas distinguen las etapas, las curvas, las variantes de evaluación y los archivos documentales. Cada registro enlaza a su evidencia en `Artifacts`. `manifest.json` contiene los registros; `inventario.json` indica ZIP de procedencia, archivo, ruta y SHA-256. Los archivos idénticos se almacenan una vez en el paquete. No se incluyen datasets de imágenes o vídeos completos ni se ejecutan los scripts históricos; los pesos son artefactos, no modelos registrados en Model Registry.

- E0: evidencias parciales de referencia, dentro del ZIP E1.
- E1 color y gris: **sí existía MLflow**; dos runs originales recuperados del directorio `mlruns`. Los identificadores originales y metadatos/params/metrics se conservan; se importan como nuevas runs con sus curvas CSV, no se reutilizan sus IDs ni se simulan fechas de entrenamiento. Las métricas originales se registran con prefijo `evaluacion_` y las curvas con sus pasos de época.
- Baseline de 10 clases, E34–E44: curvas y comparativas que se conservan. E34–E38 registran combinaciones y resultados, incluidas variantes descartadas. E36 se registra por vídeo, modelo y valor.
- E45–E46: comparación del candidato de refuerzo del detector de cartas completas; E46 se descartó en la aplicación.
- E47: lector nuevo, reglas, resultados y comparaciones con E45.
- E48: documentación de despliegue móvil. Los cinco pesos de E48 coinciden byte a byte con E47. No representa entrenamiento ni evaluación nueva.

No se han recuperado registros individuales de E2–E33. Tampoco se presupone que existan métricas de todos los ensayos. Los archivos de origen conservados permiten ampliar este paquete más adelante. Las pruebas históricas se reutilizaron para elegir variantes, por lo que no constituyen una prueba de generalización independiente. No comparar mAP con tasa de manos exactas ni métricas de ventana con métricas por vídeo. En los resultados de E34–E38 los porcentajes originales permanecen en escala 0–100; las tasas derivadas de manos están en escala 0–1.

## Verificación y límites

Se verificaron los hashes, los archivos, los identificadores únicos y la validez numérica de las métricas y series con `python importar_experimentos.py --validar`. Se recalcularon las manos exactas y valores acertados respetando multiplicidades. E45: 13/22 y 74/88; E47: 15/22 y 79/88. Las dos versiones se comparan sobre las mismas 22 manos históricas; no se debe presentar la diferencia como una estimación independiente de generalización.

No se pudo instalar MLflow en el entorno de creación del paquete. Los archivos Python se compilaron y el manifiesto se validó, pero el servidor real, la instalación Docker y la importación real quedan pendientes de comprobar en el PC de destino. El paquete contiene un importador; la base de datos se crea en el primer arranque, no está precargada. Las dependencias se resuelven al instalar MLflow 3.x.

## Comandos de diagnóstico

```powershell
docker compose ps
docker compose logs --tail 100 mlflow
```

En Python local, para verificar sin instalar MLflow:

```powershell
py -3.12 importar_experimentos.py --validar
```

Si la importación se interrumpe, vuelve a iniciar; las runs terminadas correctamente se omiten, y las incompletas se marcan FAILED antes de reintentar. No borres la base si quieres conservar experimentos que hayas añadido.
