import os
from pathlib import Path

def _fix_path(env_name: str) -> Path:
    _dir = os.getenv("VIRTUAL_ENV")
    if not _dir:
        raise OSError(f"Please update {env_name} in .env")
    _path = Path(_dir)
    if not _path.exists():
        raise FileNotFoundError(f"{_dir} do not exist")
    return _path


def get_project_root() -> Path:
    return _fix_path("LOCAL_WORKING_DIR")


def get_data_dir() -> Path:
    return _fix_path("DATA_DIR")


if __name__ == "__main__":
    print(get_project_root)