import uvicorn
import requests
from pathlib import Path


def generate_sample_db(url):
    local_path = Path("Chinnok.db")
    response = requests.get(url, timeout=30)
    if response.status_code == 200:
        local_path.write_bytes(response.content)
    else:
        print('Failed to download file')


url = "https://storage.googleapis.com/benchmarks-artifacts/chinook/Chinook.db"
generate_sample_db(url)

if __name__ == "__main__":
    uvicorn.run(
        "server:app",
        port=8080,
    )