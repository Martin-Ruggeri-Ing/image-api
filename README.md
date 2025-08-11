
# File: README.md

# SDXL Image Pipeline

Proyecto: pipeline para generar imágenes por escena de un guion usando Stable Diffusion (AUTOMATIC1111) con FastAPI, Redis y RQ.

## Resumen

Este repositorio contiene un servicio backend mínimo (sin frontend) que:

- recibe un guion en texto y lo divide en escenas,
- construye un `prompt` por escena usando tres niveles de plantilla (canal, guion y escena),
- encola trabajos asíncronos en Redis/RQ para generar imágenes con un servidor local de AUTOMATIC1111 (Stable Diffusion),
- guarda imágenes en almacenamiento local y cachea rutas por hash de prompt en Redis,
- expone endpoints simples para iniciar la generación y consultar el estado.

## Estructura principal

- `docker-compose.yml` : arranca servicios necesarios (Redis y el contenedor de AUTOMATIC1111 en el ejemplo).
- `app/` : código fuente en Python (FastAPI, lógica de prompts, generador de imágenes y tareas RQ).
- `requirements.txt` : dependencias Python.
- `worker_start.sh` : script de ejemplo para iniciar un worker RQ.
- `generated/` : carpeta por defecto donde se guardan las imágenes generadas.

## Requisitos previos

- Docker y Docker Compose
- Python 3.10+ y `pip`
- GPU (recomendado) para ejecutar AUTOMATIC1111 con SDXL localmente; si no tenés GPU podés usar la versión CPU del contenedor (muy lento) o una API externa.

## Variables de entorno (opciones)

- `REDIS_URL` (por defecto: `redis://localhost:6379/0`)
- `AUTOMATIC1111_URL` (por defecto: `http://localhost:7860`)
- `IMAGE_STORAGE_PATH` (por defecto: `./generated`)

Puedes exportarlas en tu shell o añadir un `.env` si lo preferís.

## Levantar todos los servicios (modo desarrollo)

1. Iniciar Redis y AUTOMATIC1111 con docker-compose (el `docker-compose.yml` incluido es un ejemplo mínimo):

```bash
docker-compose up -d
```

> Nota: el contenedor `automatic1111/stable-diffusion-webui` descargará modelos y puede pedir configuración adicional. Asegurate de que la API esté disponible en `http://localhost:7860`.

2. Crear y activar un entorno virtual Python e instalar dependencias:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

3. Levantar la API FastAPI:

```bash
export REDIS_URL=redis://localhost:6379/0
export AUTOMATIC1111_URL=http://localhost:7860
export IMAGE_STORAGE_PATH=./generated
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

4. Iniciar un worker RQ (en otra terminal):

```bash
export REDIS_URL=redis://localhost:6379/0
export PYTHONPATH=.
rq worker --url $REDIS_URL
```

> Alternativa: ejecutar `sh worker_start.sh` (el script incluido) — adapta la URL de Redis si fuera necesario.

## Endpoints principales

### POST /generate_from_script

Este endpoint recibe JSON con 3 parámetros: `channel`, `script_template` y `script_text`.

Ejemplo (curl):

```bash
curl -X POST "http://localhost:8000/generate_from_script" \
  -H "Content-Type: application/json" \
  -d '{
    "channel": {"channel":"ForjarIngresos","palette":["#0B3D91","#F5A623","#FFFFFF"],"logo_placement":"bottom-right","typography":"Montserrat SemiBold","style_tokens":"minimal corporate, semi-realistic, cinematic lighting"},
    "script_template": {"title":"Cómo crear negocios rentables","topic_tags":["negocios","inversiones"],"audience":"25-40","tone":"didáctico","visual_metaphors":["gráficos ascendentes"]},
    "script_text": "Presentacion: El anfitrion explica la idea.

Escena 2: Ejemplo práctico: Una persona trabajando en un laptop."
  }'
```

Respuesta: se devolverá una lista de jobs encolados con `scene_number` y `job_id`.

### GET /job_status/{job_id}

Devuelve el estado del job RQ (status, resultado cuando esté disponible).

### GET /image/{filename}

Devuelve la ruta local del archivo generado (no sirve como streaming HTTP directo en esta implementación simple).

## Detalles de implementación y comportamiento

- **Segmentación de escenas**: simple división por bloques de texto separados por líneas en blanco. Es una heurística básica; podés mejorar con NLP.
- **Prompt building**: `PromptBuilder` concatena tokens de la plantilla de canal + plantilla del guion + contenido de la escena en un prompt plano que se envía a la API de AUTOMATIC1111 `/sdapi/v1/txt2img`.
- **Cache**: se hace hashing SHA256 del prompt final. Si existe entrada en Redis con ese hash se evita generar la imagen otra vez y se devuelve la ruta cached.
- **Storage**: las imágenes resultantes se guardan en `IMAGE_STORAGE_PATH` con nombres `scene_{n}_{hash8}.png`.
- **Worker**: se utiliza RQ (Redis Queue). Los jobs encolan la llamada a `TaskRunner.generate_scene_image`.
- **Logging**: configuración simple de logging por consola (ayuda para debug).

## Buenas prácticas y ajustes sugeridos

- En producción, serví las imágenes estáticas con un server (Nginx) o subí a un storage objeto (S3) y devolvé URLs públicas.
- Para reproducibilidad, asigná o calculá seeds controlados por escena (y guardalos en la DB junto con el prompt y hash).
- Añadí un proceso de post-procesado (upscaling con Real-ESRGAN, reparación facial GFPGAN) si las imágenes contienen rostros.
- Controlá el tamaño de la cola y concurrent workers según la capacidad del servidor que ejecuta AUTOMATIC1111.
- Para gran volumen, planteá separar el servicio de generación en su propio clúster con balanceo y workers que pidan a un servidor de modelos central.

## Troubleshooting

- Si `requests.post` a `AUTOMATIC1111_URL/sdapi/v1/txt2img` falla, comprobá que AUTOMATIC1111 esté respondiendo en `http://localhost:7860` y que la API esté habilitada (`--api` en los args del contenedor).
- Si RQ no procesa jobs: verificá la conexión a Redis y que los workers estén corriendo apuntando al mismo `REDIS_URL`.
- Si las imágenes no aparecen en `generated/`, comprobá permisos del directorio y que `IMAGE_STORAGE_PATH` sea accesible para el proceso Python.

## Extensiones recomendadas

- Endpoint para re-generar una sola escena (editar prompt y re-enqueue).
- Endpoint para descargar un ZIP con todas las imágenes y el JSON con metadata.
- Integración de un pequeño frontend para revisar/curar imágenes y exportar como storyboard.

## Licencia

Código entregado como punto de partida. Adaptalo según tu uso.

## Diagrama de actividad (Mermaid)

```mermaid
flowchart TD
  A[Recibir POST /generate_from_script] --> B[Dividir guion en escenas]
  B --> C[Construir prompt por escena (canal + guion + escena)]
  C --> D{¿Prompt encontrado en cache?}
  D -- Sí --> E[Devolver ruta cached y marcar escena como "cached"]
  D -- No --> F[Encolar job en Redis (RQ)]
  F --> G[Worker RQ toma job]
  G --> H[Generar imagen: llamar AUTOMATIC1111 /sdapi/v1/txt2img]
  H --> I[Recibir imagen (base64) y decodificar bytes]
  I --> J[Guardar imagen en almacenamiento local]
  J --> K[Guardar mapping prompt_hash -> path en Redis cache]
  K --> L[Actualizar job como completado con path]
  E --> M[Cliente consulta estado via /job_status/{job_id}]
  L --> M
```
