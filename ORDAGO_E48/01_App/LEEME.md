# Órdago · Mesa E48 con reconocimiento E47

Para usar el móvil, abre MOVIL.cmd y consulta MOVIL_E48.md en la carpeta superior. Las instrucciones siguientes corresponden al modo exclusivo de portátil.

## Abrir en Windows con Docker Desktop

1. Extrae todo el ZIP en una carpeta con permisos de escritura. Arranca Docker Desktop en modo Linux.
2. Abre INICIAR.cmd. La primera compilación descarga dependencias y ejecuta las pruebas. Si prefieres PowerShell en esa carpeta, usa `docker compose up --build -d --wait`.
3. Abre http://127.0.0.1:8000 en el mismo ordenador. Para detenerlo usa `docker compose down`. Los datos quedan en la carpeta datos.
4. Si falla el inicio, revisa `docker compose logs ordago`. Para repetir las pruebas usa `docker compose run --rm ordago python -m pytest -q`.

También admite Python 3.12 en entorno virtual. Instala con `python -m pip install torch==2.8.0 torchvision==0.23.0 --index-url https://download.pytorch.org/whl/cpu`, luego `python -m pip install -r requirements.txt` y ejecuta `python -m uvicorn app:app --host 127.0.0.1 --port 8000`. Usa app:app para disponer de todas las funciones.

## Prueba rápida

- Sube ejemplos/separadas.jpg (7, 10, 11, 12) y ejemplos/abanico.jpg (10, 11, 12, 12). Revisa las cuatro casillas antes de confirmar. El primer análisis tarda más porque carga los pesos. Puedes corregir cualquier valor o introducir los cuatro a mano.
- Reinicia, introduce 12, 12, 7, 5 y marca Dos reyes. Grande debe dar 100 % porque los cuatro reyes están en vuestra pareja. Retira la seña y vuelve a calcular.
- En Partida elige quién es mano. Los asientos siguen el orden Yo, Rival 1, Compañero, Rival 2. Introduce el marcador al inicio de la mano. Registra cada ronda completa de mus, repón las cartas descartadas y señala quién corta. La posición del corte queda en Registro.
- Elige el lance y el actor, envida y calcula antes de responder. Sumar añade piedras a la apuesta anterior. Para responder, selecciona al jugador de la otra pareja. En pares y juego completa las declaraciones de los otros tres jugadores. Usa Cerrar sin envite si corresponde. El orden de registro queda a cargo del usuario.
- Al acabar, introduce todas las piedras realmente ganadas por cada pareja, incluidos los dejes, una sola vez. Si se aceptó un órdago, suma al ganador lo que falte para la meta. Cerrar mano rota el turno. Reiniciar borra la partida activa. Deshacer funciona hasta recargar.

## Supuestos y límites

Baraja española de 40 cartas, cuatro reyes y cuatro ases. Dos y tres valen su número. Trío equivale a medias y cuatro iguales cuentan como duples. Los empates favorecen al primero desde mano. La meta inicial es de 40 piedras y se puede cambiar.

Las señas son restricciones simultáneas. Dos reyes y Dos ases exigen pareja simple. Medias admite cualquier trío. Duples incluye cuatro iguales. Ciego significa sin pares ni juego. Juego incluye 31. Los descartes del compañero borran sus señas. Los descartes propios quedan excluidos hasta indicar rebarajado. Las rondas, el corte y los cambios ajenos quedan registrados para estudiar su efecto con datos de juego reales. No se asigna fuerza a esas acciones ni se estiman faroles o políticas de descarte.

El motor enumera 715 manos por valores y muestrea hasta 6.000 repartos compatibles, ponderados por combinaciones físicas sin reposición, con semilla fija. Los porcentajes son estimaciones, redondeadas a una décima. El valor esperado expresa piedras a favor menos piedras en contra, con envites y premios de cada lance. Si nadie tiene pares se computan cero piedras en ese reparto. Juego y punto son excluyentes. Un lance concedido refleja la concesión.

Los dejes se cobran antes del tanteo. El cierre proyecta el resultado de esta mano con los envites pendientes aceptados. Un órdago aceptado decide el juego. El consejo de querer o rechazar un envite rival ordinario compara el saldo del lance y puede diferir de la mejor estrategia para el marcador. No predice el resto de la partida.

Aprender conserva el ejercicio individual original frente a un rival aleatorio, su puntuación y su historial. Es una herramienta didáctica independiente del cálculo por parejas.

## Visión y comprobación

Ambos detectores se ejecutan en serie sobre la misma foto. Se priorizan cuatro cartas completas separadas. Si faltan cartas o se solapan y hay cuatro índices seleccionados, se usan los números. También se pueden completar detecciones parciales con índices exteriores. No hay análisis continuo de vídeo. Una discrepancia requiere revisión.

El fichero histórico de E45 evaluacion.csv contiene los dos resultados y la propuesta final. Se compara el conjunto de cuatro números con repeticiones, sin ordenar por posición ni exigir palo. Aciertos de la propuesta antes de corregirla manualmente, 10/10 en separadas y 13/22 en el test E44 con cuatro valores de referencia. Se excluyeron los registros 87 y 90 por tener cinco y tres referencias. Son muestras pequeñas ya conocidas del proyecto. No se ha certificado independencia respecto al entrenamiento de todos los modelos.

Los resultados de E47 están en 02_Experimento/trabajo/app.csv. Consulta el guion para interpretar los datos. Uso local sin autenticación. No expongas el servidor a internet.
