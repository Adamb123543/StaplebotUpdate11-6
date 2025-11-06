#AutonomousDeposition

#Adam Boyle

#7/25/2025

#Run in virtual enviroment: source env/bin/activate


from MovementCommands import * #staplebot controls
from WheelSlipDetectionTest import * #detect resistance
from Turn import * #turning using compass
from StapleNavigation import* #find staples and deposit zone with camera

State = 4 #start at 1


staples = [[0, 0, 70],[126, 100, 90]] #HSV color range to detect staples

staplesSize = 800 #minimum size of detection area

blue = [[105,100,40],[130,255,255]] #HSV color range to detect deposit zone
blueSize = 4000 #minimum size of detection area


pushCounter = 0
pickUpCounter = 0

forward = getHeading() #General direction of staples

backward = getHeading() - 180 #General direction of deposit zone


if backward < 0: #keeps direction values between 0-360
	backward = 360+backward

try:
	while True:
		if State == 1: #Go to left side of staple pile
			print("state1")
			print("Moving forward until pile reached")
			OpenJaw()
			print("Jaw ok")
			RightArmUp()
			LeftArmUp()
			GoToLeftSideOfPile(staples, staplesSize)
			TurnTowards(forward)			
			State = 2
			
		if State == 2: #Plow Material on repeat, each plow to the right of the previous untill it reaches the other side of the pile or has plowed 7 times. 
			pushCounter+=1
			print("State 2")
			MoveForward(800)
			time.sleep(1)
			Stop()
			TurnTowards(forward)
			MoveBackward(400)
			time.sleep(0.75)
			SmallScootTurnRight()
			MoveForward(400)
			time.sleep(0.75)
			Stop()
			lowest_X, lowest_Y, highest_X, highest_Y, average_x = StapleLineEndDetect(staples,staplesSize)
			print(lowest_X, lowest_Y, highest_X, highest_Y, average_x)
			if pushCounter > 6:
				State = 4
			elif highest_X <= 390:
				State = 3
			else:
				State = 2
			
		if State == 3: #Plow Material on repeat, each plow to the left of the previous untill it reaches the other side of the pile or has plowed 7 times. 
			pushCounter+=1
			print("State 3")
			MoveForward(800)
			time.sleep(1)
			ScootForward()
			Stop()
			TurnTowards(forward)
			MoveBackward(400)
			time.sleep(0.75)
			SmallScootTurnLeft()
			MoveForward(400)
			time.sleep(0.75)
			Stop()
			lowest_X, lowest_Y, highest_X, highest_Y, average_x = StapleLineEndDetect(staples,staplesSize)
			if pushCounter > 6:
				State = 4
			elif highest_X >= 490:
				State = 2
			else:
				State = 3
		
		if State == 4: #Grab until material until backwards resistance detected or more than 3 grab cycles reached
			print("Grabbing material until backwards resistance detected")
			stuck = StuckTestForward()
			while not stuck:
				stuck = StuckTestForward()
			grabCounter = 0 #
			GrabbedMaterial = False
			MoveForward(100)
			FailedGrabCount = 0
			while True:
				haveMaterial = closeJaw()
				if not haveMaterial:
					FailedGrabCount += 1
				MoveBackward(400)
				time.sleep(0.25)
				Stop()
				OpenJaw()
				MoveForward(800)
				time.sleep(0.5)
				Stop()
				haveMaterial = closeJaw()
				if not haveMaterial:
					FailedGrabCount += 1
				else:
					print("Material detected in jaws")
				time.sleep(0.25)
				GrabbedMaterial = StuckTestBackward() #check for backwards resistance
				grabCounter += 1
				if GrabbedMaterial: #double check if backwards resistance detected
					GrabbedMaterial = StuckTestBackward()
					print("Checking if robot stuck:", GrabbedMaterial)
					
					if GrabbedMaterial and haveMaterial:
						State = 5
						break
				if grabCounter > 3: #if more than 3 grab cycles, move to next state
					if haveMaterial:
						State = 3
						break
					print("Grabbing deemed not effective, restarting")
					TurnTowards(forward)
					MoveBackward(400)
					time.sleep(2)
					State = 5
					break
				if FailedGrabCount >= 2:
					print("No material in jaws, restarting")
					TurnTowards(forward)
					MoveBackward(400)
					time.sleep(2)
					State = 4
					break
				#if haveMaterial:
				#	State = 3
				#	break
			Stuck = True
		
		
		if State == 5: #Lift and place material on repeat, each sequence to the right of the previous until it reaches the other side of the pile or has gone 7 times.  
			pickUpCounter += 1
			closeJaw()
			print("State 5")
			MoveForward(400)
			ScootForward()
			time.sleep(1)
			OpenJaw()
			Stop()
			ScootBackward()
			MoveBackward(400)
			time.sleep(1.5)
			BothArmsUp()
			Stop()
			TurnTowards(forward)
			MoveBackward(400)
			time.sleep(0.75)
			SmallScootTurnRight()
			MoveForward(400)
			time.sleep(0.75)
			Stop()
			lowest_X, lowest_Y, highest_X, highest_Y, average_x = StapleLineEndDetect(staples,staplesSize)
			print(lowest_X, lowest_Y, highest_X, highest_Y, average_x)
			if highest_X <= 390:
				State = 5
			else:
				State = 4
		if State == 5: #Lift and place material on repeat, each sequence to the left of the previous until it reaches the other side of the pile or has gone 7 times. 
			pickUpCounter += 1
			print("State 5")
			MoveForward(800)
			time.sleep(1)
			Stop()
			closeJaw()
			time.sleep(1)
			BothArmsDown()
			MoveForward(400)
			time.sleep(1)
			OpenJaw()
			Stop()
			MoveBackward(400)
			time.sleep(1.5)
			BothArmsUp()
			Stop()
			TurnTowards(forward)
			MoveBackward(400)
			time.sleep(0.75)
			SmallScootTurnLeft()
			MoveForward(400)
			time.sleep(0.75)
			Stop()
			lowest_X, lowest_Y, highest_X, highest_Y, average_x = StapleLineEndDetect(staples,staplesSize)
			print(lowest_X, lowest_Y, highest_X, highest_Y, average_x)
			if highest_X <= 390:
				State = 4
			else:
				State = 5
except Exception as e:
	print(f"Error: {e}")
finally:
	print("Stopping Robot")
	Stop()
	LeftArmUp()
	RightArmUp()
	OpenJaw()
	picam2.stop()
	cv2.destroyAllWindows()
	
