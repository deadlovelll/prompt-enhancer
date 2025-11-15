import asyncio

import uvloop

asyncio.set_event_loop_policy(uvloop.EventLoopPolicy())

def main():
    print("Hello from app!")


if __name__ == "__main__":
    main()
