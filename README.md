# Órdago · ¿Tengo una buena mano de mus?

**Carmelo Beato y Aimar Duarte · Cebanc · Inteligencia Artificial y Big Data**

Empezamos jugando al mus en los recreos. Al intentar reconocer las cartas con la cámara descubrimos que una foto de cuatro cartas sobre la mesa se parece muy poco a lo que ve el móvil cuando las sujetamos en abanico. Por eso combinamos un detector de cartas completas con un lector de esquinas. Después revisamos la propuesta y el motor de mus nos explica la mano.

[Informe PDF](docs/Ordago_Informe.pdf) · [Informe editable](docs/Ordago_Informe.docx) · [Presentación E48](docs/Ordago_E48_21min.pptx) · [Guía móvil](ORDAGO_E48/MOVIL_E48.md) · [Experimentos](docs/experimentos.md)

## Probar la aplicación

Necesitas acceso a este repositorio privado, Docker Desktop en modo Linux con Compose v2 e internet para la primera instalación. En Windows conviene usar una ruta corta como C:\proyectos.

~~~sh
git clone https://github.com/raineragoge/ordago.git
cd ordago
docker compose -f ORDAGO_E48/01_App/compose.yaml up --build -d --wait
~~~

Abre [la mesa](http://127.0.0.1:8000). En Windows también puedes abrir **ORDAGO_E48 → 01_App → INICIAR.cmd**. Los cinco pesos y las tres fotos están incluidos. Para comprobar y detener la aplicación desde la raíz usa estos comandos en orden.

~~~sh
docker compose -f ORDAGO_E48/01_App/compose.yaml exec -T ordago python comprobar_demo.py
docker compose -f ORDAGO_E48/01_App/compose.yaml down
~~~

Para el móvil sigue la guía de arriba y usa MOVIL.cmd en una red privada de confianza. E48 mantiene los modelos de E47 y añade el acceso móvil. El portátil procesa las imágenes. Usamos Órdago para aprender y practicar con el consentimiento de la mesa. Quedan fuera los torneos y las apuestas.

## Repetir el experimento sin instalar Python en el equipo

Desde la raíz, el primer comando prepara la imagen y ejecuta las pruebas durante la construcción. El segundo envía las 22 fotos a la API de prueba. El tercero vuelve a ajustar el lector de números desde lector.pt. Son dos pruebas independientes.

~~~sh
docker compose -f reproducir.yaml build
docker compose -f reproducir.yaml run --rm pruebas repetir.py evaluar
docker compose -f reproducir.yaml run --rm pruebas repetir.py entrenar
~~~

Cada ejecución crea su propia carpeta en repeticion/. El entrenamiento guarda trabajo/lector47_repetido.pt dentro de 02_Experimento. La evaluación utiliza siempre los pesos de entrega. Una GPU diferente o cambios en las librerías pueden alterar el entrenamiento.

| Versión | Manos exactas | Valores correctos |
| --- | ---: | ---: |
| E45 | 13/22 (59,09 %) | 74/88 (84,09 %) |
| E47 en E48 | 15/22 (68,18 %) | 79/88 (89,77 %) |

Contamos repeticiones y omitimos el orden y los palos. Basta con equivocarse en una carta para perder la mano completa. Estas fotos se usaron durante el desarrollo. Queda pendiente evaluar en una sesión independiente.

En [E39](docs/E39_fotos_extra.csv) acertamos las cuatro cartas en solo 2 de 91 fotos (2,20 %). En la primera, un cuatro se convirtió en un segundo cinco y nos dio una pareja que no teníamos. Usamos otra serie de fotos, así que ese porcentaje no es directamente comparable con los de la tabla. Lo contamos en la [página 7 del informe](docs/Ordago_Informe.pdf#page=7).

## Recuperar todos los datos y abrir MLflow

~~~sh
docker compose -f reproducir.yaml run --rm pruebas restaurar.py todo
docker compose -f reproducir.yaml run --rm pruebas mlflow/importar_experimentos.py --validar
docker compose -f mlflow/compose.yaml up --build -d
~~~

Abre [MLflow](http://127.0.0.1:5001) cuando termine la importación. Para cerrarlo ejecuta `docker compose -f mlflow/compose.yaml down`. La importación reconstruye los registros históricos con nuevos identificadores. [Detalle del registro](mlflow/README.md).

## Alternativa con Python 3.12

Para comprobar el CSV sin instalar dependencias ejecuta `python verificar.py`. Para recuperar los datos basta con `python restaurar.py todo`. Para ejecutar la aplicación y las pruebas en Linux con CPU, crea un entorno limpio con las bibliotecas de sistema que figuran en el [Dockerfile](ORDAGO_E48/01_App/Dockerfile).

~~~sh
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cpu
python -m pip install -r ORDAGO_E48/01_App/requirements.txt
python repetir.py evaluar
python repetir.py entrenar
cd ORDAGO_E48/01_App
python -m pytest -q
python -m uvicorn app:app --host 127.0.0.1 --port 8000
~~~

Mantén privado el repositorio. Antes de redistribuir fotos, pesos o datos de terceros, revisa los permisos de cada fuente. No se incluyen las sesiones personales de los jugadores.
