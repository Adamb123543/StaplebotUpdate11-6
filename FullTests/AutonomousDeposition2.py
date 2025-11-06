#AutonomousDeposition

#Adam Boyle

#7/25/2025

#Run in virtual enviroment: source env/bin/activate

#Place the robot so that it is pointed at the main pile of staples. The robot 
#will move forward, using its camera and wheel speed sensors to determine if 
#it has reached the pile of staples. After reaching the pile of staples, a
#grabbing sequence will begin. After either a certain number of grabs is completed
#or backwards resistance is felt, the staplebot will go through a sequence of
#pushing, pulling, and tearing until no backwards resistance is felt. At this point
#the robot uses it's compass module to turn towards the other side of the arena
#where it will use its camera to sense for the blue marker where the staples are to
#be deposited. The robot will go to the marker and deposit the staples. Then it will
#back up and move forward again, using its open jaws as a plow to compress the staples
#together. After this the robot uses its compass to turn back towards the main pile
#of staples. At this point, the cycle will restart. 


from MovementCommands import * #staplebot controls
from WheelSlipDetectionTest import * #detect resistance
from Turn import * #turning using compass
from StapleNavigation import* #find staples and deposit zone with camera

State = 1 #start at 1

#staples = [[90, 90, 90],[126, 126, 126]]
#staples = [[0, 0, 40],[180, 50, 130]]
staples = [[0, 0, 70],[126, 100, 90]] #HSV color range to detect staples

staplesSize = 800 #minimum size of detection area

blue = [[105,100,40],[130,255,255]] #HSV color range to detect deposit zone
blueSize = 4000 #minimum size of detection area


grabCounter = 0

forward = getHeading() #General direction of staples

backward = getHeading() - 180 #General direction of deposit zone


if backward < 0: #keeps direction values between 0-360
	backward = 360+backward

try:
	while True:
		if State == 1: #use camera to navigate to staple pile
			print("Moving forward until pile reached")
			OpenJaw()
			print("Jaw ok")
			RightArmUp()
			LeftArmUp()
			GoToStaples(staples, staplesSize)
			print("state2")
			
			State = 2
			
		if State == 2: #Grab until material until backwards resistance detected or more than 3 grab cycles reached
			print("Grabbing material until backwards resistance detected")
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
						State = 3
						break
				if grabCounter > 3: #if more than 3 grab cycles, move to next state
					if haveMaterial:
						State = 3
						break
					print("Grabbing deemed not effective, restarting")
					TurnTowards(forward)
					MoveBackward(400)
					time.sleep(2)
					State = 1
					break
				if FailedGrabCount >= 2:
					print("No material in jaws, restarting")
					TurnTowards(forward)
					MoveBackward(400)
					time.sleep(2)
					State = 1
					break
				#if haveMaterial:
				#	State = 3
				#	break
			Stuck = True
		#	State = 3
		
		if State == 3: #run tearing sequence until material seperated
			Stuck = StuckTestBackward()
			if not Stuck:
				State = 4
			print("Tearing away material")
			while Stuck:
				MoveBackward(400)
				time.sleep(0.25)
				Stop()
				BothArmsDown()
				BackAndForth()
				BothArmsUp()
				OpenJaw()
				time.sleep(0.25)
				MoveForward(400)
				time.sleep(0.25)
				closeJaw()
				time.sleep(0.25)
				OpenJaw()
				time.sleep(0.25)
				closeJaw()
				time.sleep(0.4)
				MoveBackward(400)
				time.sleep(0.5)
				Stop()
				Stuck = StuckTestBackward() #check if backwards resistance detected
				print(Stuck)
				if Stuck: #backwards resistance detected, keep tearing away material
					MoveForward(400)
					time.sleep(0.75)
					Stop()
				if not Stuck: #if no backwards resistance detected, double check and move to next state
					haveMaterial = closeJaw()
					Stuck = StuckTestBackward()
					if not Stuck and haveMaterial:
						State = 5 ########################################################################CHANGE THIS BACK TO 4, THIS IS 5 TO TRY PLACING STAPLES ONTOP OF STAPLES!
						
		if State == 4: #Use camera and compass to navigate to deposit zone marked with blue
			
			print("Moving backward to deposit material")
			
			MoveBackward(400)
			time.sleep(1)
			Stop()			
			backwardDirection = abs(getHeading() - backward)
			print("Turning to deposit material")
			#Turn(0,backwardDirection+20)
			TurnTowards(backward)
			Stop()
			PlaceNextToStaples(staples, staplesSize)
			SmallScootTurnRight()
			State = 6
			

		if State == 5:
			print("Moving backward to deposit material")
			closeJaw()
			MoveBackward(400)
			time.sleep(1)
			Stop()			
			backwardDirection = abs(getHeading() - backward)
			print("Turning to deposit material")
			#Turn(0,backwardDirection+20)
			TurnTowards(backward)
			Stop()
			#PlaceOnTopOfStaples(staples, staplesSize)
			GoToDepositZone(staples, staplesSize)
			BothArmsDown()
			MoveForward(800)
			time.sleep(3)
			Stop()
			State = 6
			
		if State == 6: #deposit and compact material. Return to staple pile.
			print("Depositing material")
			OpenJaw()
			BothArmsUp()
			time.sleep(0.5)
			MoveBackward(400)
			time.sleep(1)
			Stop()
			MoveForward(400)
			time.sleep(2.5)
			Stop()
			MoveBackward(400)
			time.sleep(2.5)
			Stop()
			closeJaw()
			time.sleep(0.3)
			forwardDirection = abs(getHeading() - forward)
			print("Using camera and compass to go to staples")
			TurnTowards(forward)
			MoveForward(400)
			time.sleep(1)
			Stop()
			GoToStaples(staples, staplesSize)
			Stop()
			
			State = 2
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
	
