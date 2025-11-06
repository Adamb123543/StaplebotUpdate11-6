from MovementCommands import * #robot movement controls
import pygame #keyboard controls
from collections import deque
pygame.init() #initializes Pygame

PRESENT_SPEED = 38

def StuckTestBackward(): #gradually decreases speed to find when wheels stall to determine if the robot is stuck (returns True when stuck) 
	speed = 200
	threshold = 90 #A lower threshold makes it more sensitive (originally 100)
	while speed > 50:
		present_speed, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, 2, PRESENT_SPEED)
		MoveBackward(speed)
		speed-=10
		if speed < threshold and present_speed == 0:
			Stop()
			return True #stuck
	Stop()
	return False #not stuck
	

def StuckTestForward(): #gradually decreases speed to find when wheels stall to determine if the robot is stuck (returns True when stuck)
	speed = 200
	while speed > 50:
		present_speed, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, 2, PRESENT_SPEED)
		MoveForward(speed)
		speed-=10
		if speed < 100 and present_speed == 0:
			Stop()
			return True #stuck
	Stop()
	return False #not stuck
	
