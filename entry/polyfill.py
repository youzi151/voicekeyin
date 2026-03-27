import os
MODEL_DIR = os.path.join(os.getcwd(), ".models")
os.environ["HF_HOME"] = MODEL_DIR
os.environ["XDG_CACHE_HOME"] = MODEL_DIR