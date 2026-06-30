import os
bind = f"0.0.0.0:{os.environ.get('PORT', '10000')}"
workers = 1
threads = 8
timeout = 120
worker_class = "gthread"
preload_app = False  
def post_fork(server, worker):
    try:
        import app as appmod
        appmod.start_background_tasks()
        server.log.info(f"[post_fork] background tasks kicked off in worker pid={worker.pid}")
    except Exception as ex:
        server.log.error(f"[post_fork] failed: {ex}")