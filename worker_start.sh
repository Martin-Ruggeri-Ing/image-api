export PYTHONPATH=.
rq worker --url redis://localhost:6379/0 app.tasks.TaskRunner.generate_scene_image