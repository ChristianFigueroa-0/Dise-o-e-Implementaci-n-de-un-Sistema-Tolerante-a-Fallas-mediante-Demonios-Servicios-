import threading
import time
import random
import logging
import signal
import sys

# 1. REGISTRO PERSISTENTE DE EVENTOS (Logging)
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(message)s",
    handlers=[
        logging.FileHandler("monitor_eventos.log", encoding="utf-8"),
        logging.StreamHandler()
    ]
)

# Bandera global para controlar el apagado limpio del sistema
sistema_activo = True
estado_servicio = {"activo": False, "instancia": 0}


# 2. MANEJO ADECUADO DE SEÑALES DEL SISTEMA (Ctrl + C / SIGTERM)
def manejar_senal_apagado(signum, frame):
    global sistema_activo
    logging.warning(f"Señal del sistema recibida ({signum}). Iniciando apagado controlado...")
    sistema_activo = False


signal.signal(signal.SIGINT, manejar_senal_apagado)
signal.signal(signal.SIGTERM, manejar_senal_apagado)


# 3. PROCESO A: SERVICIO PRINCIPAL (Simula una aplicación crítica)
def ejecutar_servicio_principal(num_instancia):
    estado_servicio["activo"] = True
    estado_servicio["instancia"] = num_instancia
    logging.info(f"[Servicio Principal #{num_instancia}] Iniciado y operando normalmente.")

    try:
        while sistema_activo and estado_servicio["activo"]:
            time.sleep(1.5)
            # Simula una probabilidad del 30% de que ocurra una falla crítica inesperada
            if random.random() < 0.30:
                raise RuntimeError(f"Error crítico de memoria en el Servicio #{num_instancia}")
            logging.info(f"[Servicio Principal #{num_instancia}] Estatus: OK (Procesando peticiones...)")
    except Exception as error:
        estado_servicio["activo"] = False
        logging.error(f"[FALLA DETECTADA] El Servicio Principal #{num_instancia} murió: {error}")


# 4. DEMONIO B: MONITOR EN SEGUNDO PLANO (Watchdog / Tolerancia a Fallas)
def demonio_monitor():
    logging.info("[Demonio Monitor] Iniciado en segundo plano. Vigilando estatus de la app...")
    contador_reinicios = 0

    while sistema_activo:
        time.sleep(2)  # Intervalo de monitoreo continuo

        if not sistema_activo:
            break

        # Verifica si el servicio principal está caído y aplica estrategia de reinicio
        if not estado_servicio["activo"]:
            contador_reinicios += 1
            logging.warning(
                f"[Demonio Monitor] ¡Servicio caído! Aplicando tolerancia a fallas "
                f"(Reinicio automático #{contador_reinicios})..."
            )
            hilo_servicio = threading.Thread(
                target=ejecutar_servicio_principal,
                args=(contador_reinicios,),
                name=f"ServicioApp-{contador_reinicios}"
            )
            hilo_servicio.start()


if __name__ == "__main__":
    logging.info("=== INICIANDO SISTEMA TOLERANTE A FALLAS ===")

    # Creamos y lanzamos el hilo DEMONIO (daemon=True) para monitoreo en segundo plano
    hilo_demonio = threading.Thread(
        target=demonio_monitor,
        name="DemonioWatchdog",
        daemon=True
    )
    hilo_demonio.start()

    # Mantenemos el hilo principal vivo escuchando señales del sistema
    try:
        while sistema_activo:
            time.sleep(0.5)
    finally:
        estado_servicio["activo"] = False
        logging.info("=== SISTEMA DETENIDO CORRECTAMENTE. Historial guardado en 'monitor_eventos.log' ===")
        sys.exit(0)
