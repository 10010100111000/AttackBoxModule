import os
import platform
import psutil

def show_status():
    print("Guardian University system status")
    print("Host: " + platform.node())
    print("CPU: " + str(psutil.cpu_percent(interval=0.2)) + "%")
    print("Memory: " + str(psutil.virtual_memory().percent) + "%")
    print("Load: " + str(os.getloadavg()))
