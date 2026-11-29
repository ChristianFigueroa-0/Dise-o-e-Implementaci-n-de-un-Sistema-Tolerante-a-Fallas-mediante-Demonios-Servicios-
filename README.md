# Diseño-e-Implementacion-de-un-Sistema-Tolerante-a-Fallas-mediante-Demonios-Servicios-
 Diseñar e implementar un que funcione en segundo plano y que forme parte de una aplicación tolerante a fallas.

# Sistema Tolerante a Fallas mediante Demonios (Watchdog / Monitor de Estatus)

Este proyecto implementa un sistema de monitoreo continuo en segundo plano (*Demonio / Watchdog*) en Python diseñado para supervisar el estado de una aplicación crítica y recuperarla automáticamente ante caídas inesperadas.

## Propuesta del Escenario

### 1. El problema que se desea resolver
En servicios críticos (como servidores web, APIs de pago o sistemas de procesamiento de datos), una caída repentina del proceso principal deja el sistema fuera de servicio hasta que un administrador interviene manualmente, generando tiempos de inactividad (*downtime*).

### 2. Por qué requiere ejecución en segundo plano
El monitor de salud (*Health Check*) debe ejecutarse de manera independiente y continua en segundo plano (`daemon=True`) sin bloquear ni interferir con las tareas que realiza la aplicación principal, permitiendo vigilar su estado en todo momento mientras el programa esté activo.

### 3. Qué tipo de falla podría ocurrir
Durante la ejecución, el servicio principal puede sufrir una excepción no controlada, un bloqueo o un cierre abrupto (simulado en este programa mediante fallos aleatorios en el servicio), provocando que su estado pase de `ACTIVO` a `CAÍDO`.

### 4. Qué estrategia de tolerancia se aplicará
Se aplica una estrategia de **autorecuperación (Self-Healing / Restart automático)** combinada con **registro persistente (Logging)** y **manejo de señales del sistema (`SIGINT`/`SIGTERM`)**:
* El demonio verifica cada 2 segundos el estado del servicio principal.
* Si detecta que el servicio murió, registra la incidencia en `monitor_eventos.log` y levanta automáticamente una nueva instancia del servicio.
* Si el usuario o el sistema operativo envían una señal de interrupción (`Ctrl + C`), el programa captura la señal y realiza un apagado controlado (*Graceful Shutdown*).

## Cómo ejecutar el programa

1. Ejecuta el script desde la terminal: `python demonio_tolerante.py`
2. Observa en consola cómo el servicio principal trabaja y cómo el demonio en segundo plano lo reinicia automáticamente cada vez que ocurre un fallo simulado.
3. Presiona `Ctrl + C` para detener el sistema de forma limpia y revisa el archivo `monitor_eventos.log` generado con todo el historial de eventos.
