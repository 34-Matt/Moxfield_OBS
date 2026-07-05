import os
import asyncio
import obsws_python as obs
from dotenv import load_dotenv
from MoxFieldOBS.MoxfieldInfo import update as MoxfieldInfo


# Load enviornment variables
load_dotenv()
HOST = os.getenv("Host")
PORT = os.getenv("Port")
PASSWORD = os.getenv("Password")

INTERVAL = float(os.getenv("SleepInterval"))
VERBOSE = int(os.getenv("Verbose"))

client = obs.ReqClient(host=HOST, port=PORT, password=PASSWORD, timeout=5)


async def main():
	global INTERVAL
	global client
	while True:
		await MoxfieldInfo(client, VERBOSE)
		await asyncio.sleep(INTERVAL)

asyncio.run(main())