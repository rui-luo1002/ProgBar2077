"""Run a short simulated upload to demonstrate ProgBar."""

from progbar2077 import ProgBar
from time import time, sleep

with ProgBar("Reconstructing Images") as bar:
    t = time()
    for i in range(1, 256):
        sleep(0.01) # execution
        bar.update(i/255, f"RUNTIME: {time()-t:.3f} s")

