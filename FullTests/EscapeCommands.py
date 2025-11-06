from MovementCommands import *
import time
from WheelSlipDetectionTest import *
from Turn import *


forward = getHeading()

while True:
	ScootTowards(forward, 20)
	MoveForward(400)
	ScootForward()
	Stop()
