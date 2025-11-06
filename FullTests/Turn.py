#getHeading() from github example codes for MMC5983MA
#Turn() By: Adam Boyle
#7/25/2025
#Turns staplebot a specific amount using magnetometer

import qwiic_mmc5983ma

import sys
import time
import math
from MovementCommands import *




def getHeading():
	#print("\nQwiic MMC5983MA Example 3 - Compass\n")

	# Create instance of device
	my_mag = qwiic_mmc5983ma.QwiicMMC5983MA()

	# Check if it's connected
	if my_mag.is_connected() == False:
		print("The device isn't connected to the system. Please check your connection", \
			file=sys.stderr)
		return

	# Initialize the device
	my_mag.begin()

	# Loop forever
	#while True:
	# Read only the x and y axes, z is assumeed to be pointing straight up
	x = my_mag.get_measurement_x_gauss()
	y = my_mag.get_measurement_y_gauss()

	# Compute heading, assuming the y-axis is the "forward" direction.
	#
	# Note - atan2 usually takes (y, x), but we have to account for a couple
	# things. The Earth's south pole is actually a  magnetic north pole, so
	# the field lines run from south to north, meaning we need to negate the
	# x and y values. Additionally, because the y-axis is the "forward"
	# direction, so we need to swap the x and y values and negate the x
	# value again to effectively rotate the coordinate system 90 degrees.
	heading = math.atan2(x, -y)

	# Convert to degrees
	heading = math.degrees(heading)

	# Change range from -180 to 180 to 0 to 360
	if heading < 0:
		heading = 360 + heading
	return heading
	# Print compass heading
	
	# Note - If the Earth's magnetic field points mostly straight up or down
	# where you live, this may be inaccurate!
	# print("Heading:", heading)

	# Delay for a moment
	#time.sleep(0.1)



def Turn(direction, degrees): #Turns robot a specific amount using magnetometer. Input 0 for turn right, 1 for turn left
	initialHeading = getHeading()
	if direction == 0:
		goal = initialHeading + degrees
		if goal > 360:
			difference = goal - 360
			goal = difference
	if direction == 1:
		goal = initialHeading - degrees
		if goal < 0:
			goal = 360 - goal
	
	reachedGoal = False
	
	while not reachedGoal:
		print(abs(goal - getHeading()))
		if direction == 0:
			if abs(goal - getHeading()) > 10:
				TurnRight()
			else:
				Stop()
				reachedGoal = True
				
		if direction == 1:
			if abs(goal - getHeading() - goal) > 10:
				TurnLeft()
			else:
				Stop()
				reachedGoal = True
			
def TurnTowards(direction): #Turns towards the input direction using scoot turns or just wheels depending on how far off the desired direction is
	tolerance = 2 #how many degrees the robot can be off by
	while True:
		count = 0
		totalAngle = 0
		while True:
			angleDifference = direction - getHeading()
			turnAngle = (angleDifference + 180) % 360 - 180 #positive = turn right, negative = turn left
			totalAngle += turnAngle
			count += 1
			if count > 10:
				break
		turnAngle = totalAngle/count
		print(turnAngle)
		if abs(turnAngle) <= tolerance: #robot has reached desired angle
			break

		if (abs(turnAngle)) > 70: #Angle difference is big, scoot turn will be used
			turnTime = 0
		elif (abs(turnAngle)) > 40:
			turnTime = 2
		elif (abs(turnAngle)) > 10:
			turnTime = 0.2
		else:
			turnTime = 0.1

		if turnAngle > 0: #turn Right
			if turnTime != 0:
				TurnRight()
				time.sleep(turnTime)
				Stop()
			else:
				ScootTurnRight()
		else: #turn left
			if turnTime != 0:
				TurnLeft()
				time.sleep(turnTime)
				Stop()
			else:
				ScootTurnLeft()

def ScootTowards(direction, tolerance): #Turns towards the input direction using scoot turns or just wheels depending on how far off the desired direction is
	while True:
		count = 0
		totalAngle = 0
		while True:
			angleDifference = direction - getHeading()
			turnAngle = (angleDifference + 180) % 360 - 180 #positive = turn right, negative = turn left
			totalAngle += turnAngle
			count += 1
			if count > 2:
				break
		turnAngle = totalAngle/count
		print(turnAngle)
		if abs(turnAngle) <= tolerance: #robot has reached desired angle
			break
		if turnAngle > 0: #turn Right
			turnRight = True
		else:
			turnRight = False
		if (abs(turnAngle)) > 100: #Angle difference is big, scoot turn will be used
			if turnRight == True:
				ScootTurnRight()
			else:
				ScootTurnLeft()
		elif (abs(turnAngle)) > tolerance:
			if turnRight == True:
				SmallScootTurnRight()
			else:
				SmallScootTurnLeft()
		else:
			break


def TurnOutput(direction): #test code to for determining sensor drift. 
	tolerance = 2 #how many degrees the robot can be off by
	while True:
		count = 0
		totalAngle = 0
		while True:
			angleDifference = direction - getHeading()
			turnAngle = (angleDifference + 180) % 360 - 180 #positive = turn right, negative = turn left
			totalAngle += turnAngle
			count += 1
			if count > 4:
				break
		turnAngle = totalAngle/count
		print(turnAngle)


#TurnTowards(300)
#TurnOutput(270)
