import os
from uuid import uuid4


# set file path for models
def dj_file_path(path: str):
    def x(instance, filename):
        return "/".join([path, f"{str(uuid4())}{os.path.splitext(filename)[1]}"])

    return x
