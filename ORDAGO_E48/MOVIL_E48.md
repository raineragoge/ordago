# Órdago E48 · Del portátil al móvil

El portátil ejecuta los modelos de E47. El teléfono toma la foto, muestra la propuesta y permite corregir y jugar. La partida del teléfono es independiente de la del portátil. El QR da acceso a la aplicación, no duplica la pantalla.

## Primera conexión en Windows

1. Extrae el ZIP completo en una carpeta nueva. Abre Docker Desktop en modo Linux. Para el primer arranque hace falta internet y Docker Compose v2 actualizado.
2. Conecta el portátil y el móvil a la misma WiFi privada de confianza. También puedes probar el punto de acceso de tu móvil si admite comunicación con el portátil.
3. En **01_App** abre **MOVIL.cmd**. Si aparece una lista, elige el número del adaptador que conecta con tu teléfono. Cuando termine la preparación aparecerá el QR en el navegador del portátil.
4. Escanea el QR con la cámara del teléfono y abre el enlace en Chrome o Safari. Si el lector abre un navegador integrado, usa la opción de abrir el enlace en el navegador normal. Permite cookies.
5. Pulsa **Hacer foto**. Coloca las cuatro cartas con los números visibles y buena luz. Si tu navegador abre el selector de archivos, toma la foto con la cámara del móvil y elige **Subir foto**. Usa JPEG si el dispositivo no admite conversión de HEIC.
6. Revisa los cuatro valores. Toca cada carta para cambiarla. Si estás midiendo resultados, abre **Prueba de reconocimiento** y pulsa **Registrar mano real** antes de continuar. Descarga el CSV en el mismo teléfono antes de cambiar de red o navegador.
7. Al terminar ejecuta **PARAR.cmd** en el ordenador. Para volver a conectar, ejecuta MOVIL.cmd y escanea el nuevo QR.

## Ensayo antes de salir

- Con la aplicación en marcha, abre **COMPROBAR.cmd**. Verifica las tres fotografías y el análisis de los cuatro lances dentro del contenedor. En modo móvil comprueba también el acceso y la generación del QR. Después prueba una foto real desde el teléfono para verificar la red.
- Si necesitas arrancar mañana sin internet en el mismo portátil, ejecuta MOVIL.cmd hoy. En caso de que Docker intente volver a descargar componentes, usa **MOVIL_SIN_INTERNET.cmd** con la imagen ya construida.
- El QR cambia en cada arranque. Para volver a verlo desde el navegador ya vinculado del portátil, abre http://127.0.0.1:8048/conexion. Mantén el portátil encendido y evita que entre en suspensión.
- Si la página no abre en el móvil, comprueba la WiFi, la selección de adaptador y si la red permite comunicación entre dispositivos. Una red escolar o de invitados puede aislarlos. Si Windows pide acceso para Docker, limítalo a la red privada de confianza. No desactives el cortafuegos.
- La conexión local utiliza HTTP, sin cifrado. No muestres el QR a terceros ni expongas el puerto 8048 a internet. Las fotos se procesan en memoria en el portátil. La aplicación guarda la sesión en el portátil y el CSV de pruebas se genera en el navegador.
- Como respaldo usa **INICIAR.cmd** para trabajar solo en el portátil en http://127.0.0.1:8000. Si Docker falla, abre **Ordago.html** para valorar cartas a mano. Ese modo no analiza fotos ni calcula la pareja.

## Qué contiene la entrega

**01_App** contiene la aplicación y sus modelos. **02_Experimento** conserva el cuaderno y los datos de E47. **03_Guia** incluye el guion para defender el entrenamiento y la demo. El apartado de arranque de ese guion describe el uso exclusivo en el portátil. E48 mantiene los cinco pesos de E47 e incorpora acceso móvil con QR. Se usa desde el navegador y no requiere instalar una app en el teléfono.
