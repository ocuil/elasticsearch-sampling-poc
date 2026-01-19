import os
import time
import random
from dotenv import load_dotenv
from elasticsearch import Elasticsearch, helpers

# Cargar variables de entorno
load_dotenv()

# Configuración de Elasticsearch
client = Elasticsearch(
    os.getenv("ES_HOST"),
    api_key=os.getenv("ES_API_KEY"),
    verify_certs=True
)

PIPELINE_ID = "limitador_porcentaje"
INDEX_NAME = os.getenv("ES_INDEX")
SAMPLING_RATE = float(os.getenv("SAMPLING_RATE", "0.10"))  # Por defecto 10%

def setup_pipeline():
    """Crea la ingest pipeline con el porcentaje de retención configurado"""
    pipeline_definition = {
        "description": "Filtrado probabilístico de logs",
        "processors": [
            {
                "drop": {
                    "if": f"Math.random() > {SAMPLING_RATE}" 
                }
            }
        ]
    }
    client.ingest.put_pipeline(id=PIPELINE_ID, body=pipeline_definition)
    retention_percentage = SAMPLING_RATE * 100
    discard_percentage = 100 - retention_percentage
    print(f"-> Pipeline '{PIPELINE_ID}' configurada ({retention_percentage:.0f}% retención, {discard_percentage:.0f}% descarte).")

def generate_logs(n=100):
    """Genera una lista de documentos de ejemplo"""
    logs = []
    niveles = ["INFO", "DEBUG", "WARN", "ERROR"]
    for i in range(n):
        doc = {
            "_op_type": "create",  # Requerido para data streams
            "_index": INDEX_NAME,
            "_source": {
                "@timestamp": time.strftime("%Y-%m-%dT%H:%M:%SZ"),
                "message": f"Log de prueba número {i}",
                "level": random.choice(niveles),
                "user_id": random.randint(1000, 9999)
            }
        }
        logs.append(doc)
    return logs

def main():
    try:
        # Verificar variables de entorno
        print("-> Verificando configuración...")
        print(f"   ES_HOST: {os.getenv('ES_HOST')}")
        print(f"   ES_INDEX: {INDEX_NAME}")
        print(f"   SAMPLING_RATE: {SAMPLING_RATE * 100:.0f}% (conservar), {100 - SAMPLING_RATE * 100:.0f}% (descartar)")
        
        # Verificar conexión
        print("-> Verificando conexión a Elasticsearch...")
        info = client.info()
        print(f"   Conectado a: {info['name']} (versión {info['version']['number']})")
        
        # 1. Preparar Pipeline e Índice
        setup_pipeline()
        
        # Limpiar índice/data stream existente para evitar datos de ejecuciones anteriores
        print(f"-> Limpiando índice/data stream '{INDEX_NAME}'...")
        try:
            # Intentar eliminar como data stream primero
            client.indices.delete_data_stream(name=INDEX_NAME)
            print(f"   Data stream '{INDEX_NAME}' eliminado correctamente.")
        except Exception as e1:
            # Si no es un data stream, intentar como índice normal
            try:
                client.indices.delete(index=INDEX_NAME)
                print(f"   Índice '{INDEX_NAME}' eliminado correctamente.")
            except Exception as e2:
                # Si no existe, no hay problema
                print(f"   El índice/data stream no existía previamente (se creará automáticamente).")
        
        # 2. Generar 500 logs
        total_enviados = 500
        print(f"-> Generando {total_enviados} logs...")
        logs = generate_logs(total_enviados)

        # 3. Enviar a ES
        print(f"-> Enviando logs a Elasticsearch...")
        success, errors = helpers.bulk(client, logs, pipeline=PIPELINE_ID, raise_on_error=False)
        print(f"   Operaciones exitosas: {success}")
        if errors:
            print(f"   Operaciones con errores: {len(errors)}")
            print(f"   Muestra de error: {errors[0]}")
        
        # Esperar un momento para que ES refresque el índice
        print("-> Esperando a que el índice se refresque...")
        time.sleep(2)
        client.indices.refresh(index=INDEX_NAME)

        # 4. Verificar resultados
        res = client.count(index=INDEX_NAME)
        total_indexados = res['count']
        
        print("\n--- RESULTADOS ---")
        print(f"Total logs enviados:    {total_enviados}")
        print(f"Total logs indexados:   {total_indexados}")
        print(f"Porcentaje real:        {(total_indexados/total_enviados)*100:.2f}%")
        print("------------------")
        
    except Exception as e:
        print(f"\n❌ ERROR: {type(e).__name__}")
        print(f"   Mensaje: {str(e)}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
