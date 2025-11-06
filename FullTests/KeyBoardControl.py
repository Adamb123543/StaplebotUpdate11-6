from MovementCommands import * #robot movement controls
import pygame #keyboard controls
pygame.init() #initializes Pygame

#W: Forward
#S: Backward
#A: Turn Left
#D: Turn Right

#Q: Lower Left Arm
#E: Lower Right Arm

#M: Shake Side To Side

#V: Vertical Jaw Down
#B: Close Grabber Jaw

running = True
pygame.display.set_mode()
while running:
	xl_present_load, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(portHandler, 1, ADDR_PRESENT_LOAD)
	#print(xl_present_load)
	for event in pygame.event.get():
		if event.type == pygame.QUIT:
			running = False
		elif event.type == pygame.KEYDOWN:
			if event.key == pygame.K_w:
				MoveForward(400)
			if event.key == pygame.K_s:
				MoveBackward(400)
			if event.key == pygame.K_a:
				TurnLeft()
			if event.key == pygame.K_d:
				TurnRight()
			if event.key == pygame.K_LSHIFT:
				closeJaw()
			if event.key == pygame.K_b:
				closeJaw()
			if event.key == pygame.K_e:
				RightArmDown()
			if event.key == pygame.K_q:
				LeftArmDown()
			if event.key == pygame.K_v:
				VerticalJawDown()
			if event.key == pygame.K_m:
				BackAndForth()
			if event.key == pygame.K_z:
				BothArmsDown()
			if event.key == pygame.K_g:
				ScootTurnLeft()
			if event.key == pygame.K_h:
				ScootTurnRight()
			if event.key == pygame.K_p:
				BothArmsDownBack()
			if event.key == pygame.K_l:
				ScootForward()
			if event.key == pygame.K_k:	
				ScootBackward()
			
		elif event.type == pygame.KEYUP:
			if event.key == pygame.K_w:
				Stop()
			if event.key == pygame.K_s:
				Stop()
			if event.key == pygame.K_a:
				Stop()
			if event.key == pygame.K_d:
				Stop()
			if event.key == pygame.K_LSHIFT:
				OpenJaw()
			if event.key == pygame.K_b:
				OpenJaw()
			if event.key == pygame.K_e:
				RightArmUp()
			if event.key == pygame.K_q:
				LeftArmUp()
			if event.key == pygame.K_v:
				VerticalJawUp()
			if event.key == pygame.K_z:
				BothArmsUp()
	
