import asyncio

async def task_a():
    print("Task A started")
    await asyncio.sleep(3)
    print("Task A completed")

async def main():
    task = asyncio.create_task(task_a())
    await task
    print("Main continues doing other work")

   
    print("Main completed")

asyncio.run(main())