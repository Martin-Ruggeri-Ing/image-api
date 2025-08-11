from fastapi import FastAPI, HTTPException
from typing import Dict
from rq import Queue
from redis import Redis
from .logger_config import LoggerConfig
from .processor import ScriptProcessor
from .tasks import TaskRunner
from .models import ChannelTemplate, ScriptTemplate
import os
redis_url = os.getenv('REDIS_URL', 'redis://localhost:6379/0')
redis_conn = Redis.from_url(redis_url)
queue = Queue(connection=redis_conn)
logger = LoggerConfig('sdxl_pipeline').configure()
app = FastAPI()
processor = ScriptProcessor()
api_url = os.getenv('AUTOMATIC1111_URL', 'http://localhost:7860')
storage_path = os.getenv('IMAGE_STORAGE_PATH', './generated')
runner = TaskRunner(api_url, storage_path, redis_url)
@app.post('/generate_from_script')
def generate_from_script(channel: Dict, script_template: Dict, script_text: str) -> Dict:
    try:
        channel_model = ChannelTemplate(**channel)
        script_model = ScriptTemplate(**script_template)
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
    scenes = processor.split_into_scenes(script_text)
    jobs = []
    for s in scenes:
        job = queue.enqueue('app.tasks.TaskRunner.generate_scene_image', channel, script_template, s.dict())
        jobs.append({"scene_number": s.scene_number, "job_id": job.get_id()})
    return {"jobs": jobs}
@app.get('/job_status/{job_id}')
def job_status(job_id: str) -> Dict:
    from rq.job import Job
    try:
        job = Job.fetch(job_id, connection=redis_conn)
    except Exception:
        raise HTTPException(status_code=404, detail='job not found')
    return {"id": job.get_id(), "status": job.get_status(), "result": job.result}
@app.get('/image/{filename}')
def get_image_path(filename: str) -> Dict:
    path = os.path.join(storage_path, filename)
    if not os.path.exists(path):
        raise HTTPException(status_code=404, detail='file not found')
    return {"path": path}
