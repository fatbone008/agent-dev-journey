people = [
    {"name": "Alice", "age": 20},
    {"name": "Bob", "age": 17}, 
    {"name": "Carol", "age": 25}
]

adults = [p["name"].upper() for p in people if p["age"] >= 18 ]
print(adults)

import httpx
import asyncio

async def get_joke():
    async with httpx.AsyncClient() as client:
        response = await client.get("https://official-joke-api.appspot.com/random_joke")
        data = response.json()
        print(data)
        print(f"{data.get('setup', 'N/A')}...{data.get('punchline', 'N/A')}")

asyncio.run(get_joke())

import json
import os

path = "data.json"
if os.path.isfile(path):
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
    data["visited"] = True
    print(data)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f)
else:
    print("File does not exist")

class TaskList:
    def __init__(self):
        self.tasks = []
    
    def add(self, task):
        self.tasks.append({"task": task, "done": False})

    def complete(self, task):
        for t in self.tasks:
            if t["task"] == task:
                t["done"] = True
                break

    def summary(self):
        done = sum(1 for t in self.tasks if t["done"])
        total = len(self.tasks)
        print(f"You have completed {done} out of {total} tasks")

async def riskyFetch(url):
    try:
        with httpx.AsuncClient() as client:
            res = await httpx.AsyncClient().get(url)
        if not res.ok:
            raise Exception(f"HTTP {res.status_code}")
        return res.json()
    except Exception as e:
        print(f"Failed: {e}")
        return None
