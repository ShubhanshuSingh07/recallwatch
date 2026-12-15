import json
from pathlib import Path

def save_raw(data : dict, filepath : str) -> None:
    path = Path(filepath)

    path.parent.mkdir(parents = True, exist_ok = True) #check if file path exists

    with path.open("w", encoding="utf-8") as file:
        json.dump(data, file, indent = 2) #dump json