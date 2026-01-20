# 🔬 Elasticsearch Sampling POC | POC de Sampling en Elasticsearch

[![Elasticsearch](https://img.shields.io/badge/Elasticsearch-9.x-005571?style=flat&logo=elasticsearch)](https://www.elastic.co/)
[![Python](https://img.shields.io/badge/Python-3.7+-3776AB?style=flat&logo=python&logoColor=white)](https://www.python.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)

[🇪🇸 Español](#español) | [🇬🇧 English](#english)

---

## 🇪🇸 Español

### 📋 Descripción

Esta Prueba de Concepto (POC) demuestra cómo reducir el volumen de datos indexados en Elasticsearch mediante **muestreo probabilístico (sampling)** aplicado directamente en el nodo de ingesta con **Ingest Pipelines**.

El objetivo es **reducir costos de almacenamiento** y mejorar el rendimiento eliminando un porcentaje configurable de logs **antes** de que sean escritos a disco.

### 🎯 Características

- ✅ **Sampling configurable**: Retiene desde 1% hasta 100% de los logs
- ✅ **Filtrado en tiempo de ingesta**: Sin impacto en el cliente
- ✅ **Sin modificación de código**: Se aplica mediante pipelines nativas
- ✅ **Totalmente aleatorio**: Distribución uniforme garantizada
- ✅ **Compatible con Data Streams**: Funciona con índices `logs-*`

### 🏗️ Arquitectura

```
Cliente Python  →  Bulk API  →  Ingest Pipeline  →  Drop Processor  →  Índice
  (500 logs)                    (sampling 10%)       (90% descartado)    (≈50 logs)
```

### 🔧 Requisitos

- Python 3.7+
- Elasticsearch 8.x o 9.x
- Acceso con API Key al cluster

### 📦 Instalación

1. **Clonar el repositorio**:
```bash
git clone https://github.com/tu-usuario/elasticsearch-sampling-poc.git
cd elasticsearch-sampling-poc
```

2. **Instalar dependencias**:
```bash
pip install -r requirements.txt
```

3. **Configurar variables de entorno**:
```bash
cp .env.example .env
```

4. **Editar `.env` con tus credenciales**:
```env
# URL de tu cluster de Elasticsearch
ES_HOST=https://tu-cluster.es.cloud.es.io:443

# API Key con permisos de escritura
ES_API_KEY=tu_api_key_base64_aqui

# Nombre del índice o data stream
ES_INDEX=logs-prueba-sampling

# Porcentaje de logs a CONSERVAR (0.01 = 1%, 0.10 = 10%, 0.50 = 50%, etc.)
# Ejemplo: 0.10 conserva 10% y descarta 90%
SAMPLING_RATE=0.10
```

### 🚀 Ejecución

```bash
python demo.py
```

### 📊 Salida Esperada

```
-> Verificando configuración...
   ES_HOST: https://tu-cluster.es.cloud.es.io:443
   ES_INDEX: logs-prueba-sampling
   SAMPLING_RATE: 10% (conservar), 90% (descartar)
-> Verificando conexión a Elasticsearch...
   Conectado a: instance-0000000003 (versión 9.2.1)
-> Pipeline 'limitador_porcentaje' configurada (10% retención, 90% descarte).
-> Limpiando índice/data stream 'logs-prueba-sampling'...
   Data stream 'logs-prueba-sampling' eliminado correctamente.
-> Generando 500 logs...
-> Enviando logs a Elasticsearch...
   Operaciones exitosas: 500
-> Esperando a que el índice se refresque...

--- RESULTADOS ---
Total logs enviados:    500
Total logs indexados:   52
Porcentaje real:        10.40%
------------------
```

### 🎛️ Configuración del Sampling

Edita `SAMPLING_RATE` en `.env` según tus necesidades:

| Objetivo | `SAMPLING_RATE` | Resultado |
|----------|-----------------|-----------|
| Conservar 1% | `0.01` | Descarta 99% - Ideal para alta volumetría |
| Conservar 10% | `0.10` | Descarta 90% - **Configuración por defecto** |
| Conservar 25% | `0.25` | Descarta 75% - Muestreo moderado |
| Conservar 50% | `0.50` | Descarta 50% - Mitad de los datos |
| Conservar 75% | `0.75` | Descarta 25% - Reducción ligera |
| Sin sampling | `1.00` | Conserva 100% - Sin descarte |



### 🔍 Detalles Técnicos

**Pipeline de Ingest**:
```json
{
  "description": "Filtrado probabilístico de logs",
  "processors": [
    {
      "drop": {
        "if": "Math.random() > 0.10"
      }
    }
  ]
}
```

**Lógica de decisión**:
- `Math.random() > SAMPLING_RATE` → **TRUE** → Documento **descartado**
- `Math.random() <= SAMPLING_RATE` → **FALSE** → Documento **conservado**

### 📚 Casos de Uso

- 💰 Reducción de costos de almacenamiento en Elasticsearch
- 📈 Análisis de tendencias sin necesidad de datos completos
- 🚀 Mejora de rendimiento en clusters con alta ingesta
- 🔍 Muestreo estadístico de logs de aplicaciones
- 🌐 Filtrado de tráfico de red o logs de acceso web

### 🔗 Referencias

- [Elasticsearch Ingest Pipelines](https://www.elastic.co/guide/en/elasticsearch/reference/current/ingest.html)
- [Drop Processor Documentation](https://www.elastic.co/guide/en/elasticsearch/reference/current/drop-processor.html)
- [Painless Scripting Language](https://www.elastic.co/guide/en/elasticsearch/reference/current/modules-scripting-painless.html)

---

## 🇬🇧 English

### 📋 Description

This Proof of Concept (POC) demonstrates how to reduce indexed data volume in Elasticsearch using **probabilistic sampling** applied directly at the ingest node via **Ingest Pipelines**.

The goal is to **reduce storage costs** and improve performance by dropping a configurable percentage of logs **before** they are written to disk.

### 🎯 Features

- ✅ **Configurable sampling**: Retain from 1% to 100% of logs
- ✅ **Ingest-time filtering**: No client-side impact
- ✅ **No code changes required**: Applied through native pipelines
- ✅ **Truly random**: Guaranteed uniform distribution
- ✅ **Data Streams compatible**: Works with `logs-*` indices

### 🏗️ Architecture

```
Python Client  →  Bulk API  →  Ingest Pipeline  →  Drop Processor  →  Index
  (500 logs)                   (10% sampling)      (90% dropped)      (≈50 logs)
```

### 🔧 Requirements

- Python 3.7+
- Elasticsearch 8.x or 9.x
- API Key access to the cluster

### 📦 Installation

1. **Clone the repository**:
```bash
git clone https://github.com/your-username/elasticsearch-sampling-poc.git
cd elasticsearch-sampling-poc
```

2. **Install dependencies**:
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**:
```bash
cp .env.example .env
```

4. **Edit `.env` with your credentials**:
```env
# Your Elasticsearch cluster URL
ES_HOST=https://your-cluster.es.cloud.es.io:443

# API Key with write permissions
ES_API_KEY=your_base64_api_key_here

# Index or data stream name
ES_INDEX=logs-test-sampling

# Percentage of logs to KEEP (0.01 = 1%, 0.10 = 10%, 0.50 = 50%, etc.)
# Example: 0.10 keeps 10% and drops 90%
SAMPLING_RATE=0.10
```

### 🚀 Usage

```bash
python demo.py
```

### 📊 Expected Output

```
-> Verifying configuration...
   ES_HOST: https://your-cluster.es.cloud.es.io:443
   ES_INDEX: logs-test-sampling
   SAMPLING_RATE: 10% (keep), 90% (discard)
-> Verifying connection to Elasticsearch...
   Connected to: instance-0000000003 (version 9.2.1)
-> Pipeline 'limitador_porcentaje' configured (10% retention, 90% discard).
-> Cleaning index/data stream 'logs-test-sampling'...
   Data stream 'logs-test-sampling' deleted successfully.
-> Generating 500 logs...
-> Sending logs to Elasticsearch...
   Successful operations: 500
-> Waiting for index refresh...

--- RESULTS ---
Total logs sent:       500
Total logs indexed:    52
Actual percentage:     10.40%
------------------
```

### 🎛️ Sampling Configuration

Edit `SAMPLING_RATE` in `.env` according to your needs:

| Goal | `SAMPLING_RATE` | Result |
|------|-----------------|--------|
| Keep 1% | `0.01` | Drops 99% - Ideal for high volume |
| Keep 10% | `0.10` | Drops 90% - **Default configuration** |
| Keep 25% | `0.25` | Drops 75% - Moderate sampling |
| Keep 50% | `0.50` | Drops 50% - Half the data |
| Keep 75% | `0.75` | Drops 25% - Light reduction |
| No sampling | `1.00` | Keeps 100% - No dropping |

### 🔍 Technical Details

**Ingest Pipeline**:
```json
{
  "description": "Probabilistic log filtering",
  "processors": [
    {
      "drop": {
        "if": "Math.random() > 0.10"
      }
    }
  ]
}
```

**Decision logic**:
- `Math.random() > SAMPLING_RATE` → **TRUE** → Document **dropped**
- `Math.random() <= SAMPLING_RATE` → **FALSE** → Document **kept**

### 📚 Use Cases

- 💰 Reduce Elasticsearch storage costs
- 📈 Trend analysis without full data retention
- 🚀 Performance improvement in high-ingest clusters
- 🔍 Statistical sampling of application logs
- 🌐 Network traffic or web access log filtering

### 🔗 References

- [Elasticsearch Ingest Pipelines](https://www.elastic.co/guide/en/elasticsearch/reference/current/ingest.html)
- [Drop Processor Documentation](https://www.elastic.co/guide/en/elasticsearch/reference/current/drop-processor.html)
- [Painless Scripting Language](https://www.elastic.co/guide/en/elasticsearch/reference/current/modules-scripting-painless.html)

---

## 📄 License

MIT License - See [LICENSE](LICENSE) file for details.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📧 Contact

For questions or suggestions, please open an issue in this repository.

---

**Version**: 1.0.0  
**Elasticsearch Compatibility**: 8.x, 9.x  
**Last Updated**: January 2026

