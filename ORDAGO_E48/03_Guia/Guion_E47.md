# ÓRDAGO · Guion de entrega E47

## Antes de clase

1. Extrae todo el ZIP en una carpeta nueva. Conserva la instalación anterior. Si ya hay otro Órdago en el puerto 8000, detén ese contenedor desde Docker Desktop.
2. Con Docker Desktop abierto en modo Linux, ejecuta `01_App/INICIAR.cmd`. Hazlo hoy con internet para que descargue las dependencias. Se abrirá http://127.0.0.1:8000. Si ves una sesión antigua, usa una ventana privada.
3. Ejecuta `01_App/COMPROBAR.cmd`. Debe terminar en «OK. Tres fotos y cuatro lances comprobados». Así también cargas los modelos antes de presentar. Para parar, usa `PARAR.cmd`.
4. Si necesitas llevarlo a otro ordenador sin internet, la imagen Docker debe estar disponible allí. El ZIP contiene los pesos pero no la imagen Docker. Como respaldo abre `01_App/Ordago.html` directamente para valorar una mano manualmente. Ese modo no analiza fotos ni simula la pareja.

## Demo en tres minutos

**0–30 s · La pregunta.** «¿Tengo una buena mano y por qué? Órdago propone las cuatro cartas de la foto. El jugador comprueba los valores antes de usar las probabilidades. Jugamos con cuatro reyes y cuatro ases. Nos importa el valor y cuántas veces aparece».

**30–80 s · Reconocimiento.** En Rápido sube `ejemplos/sietes.jpg`. Despliega «Prueba de reconocimiento». «E45 encontró un cinco y dos sietes. E47 recupera el tercer siete. Para el mus, pasar de pareja a medias cambia la decisión». Registra la mano si las cuatro cartas son correctas. Aclara que es un ejemplo conocido. Prueba también una foto inédita. Si falla, corrige los desplegables y registra el resultado. La primera predicción queda intacta.

**80–130 s · Interpretación.** «Al confirmar la mano, separamos la lectura visual del cálculo de juego. La valoración inicial compara el saldo esperado de nuestra mano con el de otras manos. Ese percentil no equivale a la probabilidad de ganar». Introduce 12, 12, 7 y 2. Continúa y marca Dos reyes del compañero. «Si la seña es cierta, nuestra pareja reúne los cuatro reyes y gana Grande». Vuelve atrás y retira la seña para enseñar el efecto en el cálculo.

**130–180 s · Límites.** «El motor muestrea hasta 6.000 repartos compatibles sin reposición y explica los cuatro lances. En Partida podemos registrar descartes y envites. La aplicación no estima faroles. En fotos, los índices tapados siguen siendo el mayor problema. Por eso medimos la predicción antes de corregirla». Muestra el CSV de pruebas.

## Qué se ha entrenado

E45 combina el detector de cartas completas con el lector de esquinas de E44. E46 reajustó el detector de cartas con 400 composiciones centradas en el 2 y el 7. Empató a 13/22 y recuperó cuatro de seis sietes. Conservamos el detector original.

En E47 se reentrenó la CNN que clasifica los números, guardada como `modelos/lector47.pt`. Partimos de `lector.pt` y usamos 233 recortes reales de entrenamiento y 1.636 recortes asignados automáticamente en 387 de las 400 composiciones. Entre ellos hay 576 doses y 524 sietes. Proceden de pocas imágenes originales y pueden contener errores de etiqueta. Se hicieron 18 épocas. Entre las épocas entrenadas se eligió la 5 ponderando por igual la tasa en los 40 índices de validación y en 480 transformaciones de esos mismos índices. El lector previo alcanzó 37/40 y el nuevo 36/40.

La Mesa localiza índices a 832, 1088 y 1408 píxeles. En cada región pondera un 37,5 % el lector original, otro 37,5 % el nuevo y un 25 % los votos del detector de números. Respeta las proporciones de fotos rectangulares mediante relleno. Conserva la prioridad de cuatro cartas completas separadas y usa los índices en abanicos o si faltan cartas. Escuela conserva el detector original de cartas.

## Resultados antes de corregir

| Prueba | E45 | E47 |
|---|---:|---:|
| Manos exactas históricas | 13/22 | 15/22 |
| Valores coincidentes con repeticiones | 74/88 | 79/88 |
| Doses recuperados | 6/6 | 6/6 |
| Sietes recuperados | 5/6 | 6/6 |
| Sietes de más | 2 | 1 |
| Manos exactas en seis fotos adicionales | 0/6 | 2/6 |

Una mano exacta requiere los cuatro valores con sus repeticiones, sin ordenar por posición ni exigir palo. Los aciertos por valor no evalúan la posición de las cajas. Las 22 manos se usaron para elegir variantes. En 11 manos de validación ambas versiones acertaron 7. Se probaron giros adicionales que no mejoraron las 15 manos. Las seis fotos de partida se seleccionaron por legibilidad y las referencias se interpretaron visualmente, sin segunda revisión. Sirvieron para probar el ajuste de proporciones. Se excluyen del ZIP por privacidad. Ninguna serie certifica rendimiento independiente. Los dos últimos casos acertados del histórico frente a E45 son 5.jpg y 93.jpg.

## Test nuevo

Antes de empezar, descarga las pruebas anteriores si las quieres conservar y borra el registro de pruebas. Prepara diez manos nuevas, por ejemplo cinco separadas y cinco en abanico. Incluye doses, sietes, repetidas y manos sin esos valores. Anota la verdad antes de mirar la predicción. Sube una sola foto por mano, comprueba los cuatro desplegables y pulsa «Registrar mano real». Cuenta también los fallos. Descarga el CSV en el mismo navegador. Informa del total de manos exactas por versión, separando las dos condiciones. No ajustes el modelo con esas diez fotos si quieres mantenerlas como test.
