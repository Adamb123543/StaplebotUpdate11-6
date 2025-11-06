#Navigation to staple pile and deposit zone for staplebot
#By: Adam Boyle
#7/25/2025

from CameraColorDetection import *
from MovementCommands import *
import time
from WheelSlipDetectionTest import *
from Turn import *

def GoToStaples(staples, staplesSize): #Robot goes to staples. Robot must start with staples in camera frame. Uses color detection. 
	OpenJaw()
	location = 0
	t = 0
	lastRound = False
	try:
		average_x = 0

		while True:
			
			lowest_location, lowest_height, highest_location, highest_height, average_x = ColorDetect(staples, staplesSize) #gather information from camera
			
			#print(lowest_location, lowest_height, highest_location, highest_height, average_x)
			if lowest_height > 400: #Far from staple pile
				t = 2
				location = average_x
				print("Going to staples using camera avg")
				if StuckTestForward() == True:
					if StuckTestForward() == True:
						print("Arrived at staples")
						break
			elif lowest_height > 300: #Getting closer to staple pile
				location = average_x

				t = 1.5
			elif lowest_height > 270: #Close to staple pile. Navigating to highest point on pile.
				location = highest_location
				t = 1
				lastRound = True
			if lowest_location == 0 and lowest_height == 0 and highest_location == 0 and highest_height == 0: #if all outputs are 0, check to see if robot has arrived at pile 
				Stuck = StuckTestForward()
				if Stuck: #double check to see if forward resistance is present
					Stuck = StuckTestForward()
					if Stuck:
						lastRound = True
				else:
					lowest_location, lowest_height, highest_location, highest_height, average_x = ColorDetect(staples, staplesSize) #check camera again
			if location < 400:	#Total width is 1280
				TurnLeft()
				time.sleep(0.15)
				Stop()
				MoveForward(400)
				time.sleep(t)
				Stop()
			if location > 480 and location != 1000:
			
				TurnRight()
				time.sleep(0.15)
				Stop()
				MoveForward(400)
				time.sleep(t)
				Stop()
			if location == 1000:
				
				Stop()
				print("Backing up")
				MoveBackward(400)
				time.sleep(0.5)
				Stop()
				
			elif location > 400 and location < 480:
				
				MoveForward(600)
				time.sleep(t)
				Stop()
			if lastRound == True:
				print("Arrived at staples")
				break
	except Exception as e:
		print(f"Error in staplenavigation: {e}")

# ~ def GoToStaples(staples, staplesSize): #Robot goes to staples. Robot must start with staples in camera frame. Uses color detection. 
	# ~ location = 0
	# ~ t = 0
	# ~ lastRound = False
	# ~ try:
		# ~ average_x = 0

		# ~ while True:
			
			# ~ lowest_location, lowest_height, highest_location, highest_height, average_x = ColorDetect(staples, staplesSize) #gather information from camera
			
			# ~ print(lowest_location, lowest_height, highest_location, highest_height, average_x)
			
			# ~ #print(lowest_location, lowest_height, highest_location, highest_height, average_x)
			# ~ if lowest_height > 400: #Far from staple pile
				# ~ t = 2
				# ~ location = average_x
				# ~ print("Going to staples using camera avg")
				# ~ if StuckTestForward() == True:
					# ~ if StuckTestForward() == True:
						# ~ print("Arrived at staples")
						# ~ break
			# ~ elif lowest_height > 300: #Getting closer to staple pile
				# ~ location = average_x
				
				# ~ t = 1.5
			# ~ elif lowest_height > 270: #Close to staple pile. Navigating to highest point on pile.
				# ~ location = highest_location
				# ~ t = 1
				# ~ lastRound = True
			# ~ if lowest_location == 0 and lowest_height == 0 and highest_location == 0 and highest_height == 0: #if all outputs are 0, check to see if robot has arrived at pile 
				# ~ Stuck = StuckTestForward()
				# ~ if Stuck: #double check to see if forward resistance is present
					# ~ Stuck = StuckTestForward()
					# ~ if Stuck:
						# ~ lastRound = True
				# ~ else:
					# ~ lowest_location, lowest_height, highest_location, highest_height, average_x = ColorDetect(staples, staplesSize) #check camera again
			# ~ if location < 400:	#Total width is 1280
				# ~ #need to turn left
				# ~ heading = getHeading()
				# ~ TurnTowards(getHeading() - 4)
			# ~ if location > 480 and location != 1000:
				# ~ heading = getHeading()
				# ~ TurnTowards(getHeading() + 4)
			# ~ if location == 1000:
				
				# ~ Stop()
				# ~ print("Backing up")
				# ~ MoveBackward(400)
				# ~ time.sleep(0.5)
				# ~ Stop()
				
			# ~ elif location > 400 and location < 480:
				
				# ~ MoveForward(600)
				# ~ time.sleep(1) #t
				# ~ Stop()
			# ~ if lastRound == True:
				# ~ print("Arrived at staples")
				# ~ break
	# ~ except Exception as e:
		# ~ print(f"Error in staplenavigation: {e}")



	
# ~ def GoToDepositZone(blue, blueSize): #Robot goes to deposit zone. Robot must start with the blue deposit zone marker in the camera frame
	# ~ t = 0
	# ~ location = 0
	# ~ try:
		# ~ while True:
			# ~ MoveForward(400)
			# ~ location, height, highest_location, highest_height, average_x = ColorDetect(blue,blueSize)
			# ~ print(location)
			# ~ if height > 350:
			
				# ~ t = 2
			# ~ elif height > 300:
				# ~ t = 1.5
			# ~ elif height > 230:
				# ~ t = 1
			# ~ elif height <230:
				# ~ Stop()
				# ~ print("Arrived at deposit zone")
				# ~ break
			
			
			# ~ if location < 400:	#Total width is 1280
				# ~ TurnLeft()
				# ~ time.sleep(0.2)
				# ~ Stop()
				# ~ MoveForward(400)
				# ~ time.sleep(t)
				# ~ Stop()
			# ~ if location > 480 and location != 1000:
				# ~ print("here2")
				# ~ TurnRight()
				# ~ time.sleep(0.2)
				# ~ Stop()
				# ~ MoveForward(400)
				# ~ time.sleep(t)
				# ~ Stop()
			# ~ if location == 1000:
				# ~ print("here3")
				# ~ Stop()
				# ~ MoveBackward(400)
				# ~ time.sleep(0.5)
				# ~ Stop()
				
			# ~ elif location > 400 and location < 480:
				# ~ print("here4")
				# ~ MoveForward(400)
				# ~ time.sleep(t)
				# ~ Stop()
	# ~ except Exception as e:
		# ~ print(f"Error in staplenavigation: {e}")



def TurnAndGoToStaples(staples, staplesSize): #Robot turns 160 degrees using compass and then goes to staples. Must be in virtual enviroment with the required downloaded libraries
	location = 0
	t = 0
	Turn(0,160)
	MoveForward(400)
	time.sleep(1)
	Stop()
	lastRound = False
	try:
		while True:
			lowest_location, lowest_height, highest_location, highest_height = ColorDetect(staples, staplesSize)
			print(lowest_location, lowest_height, highest_location, highest_height)
			if lowest_height > 400:
				t = 2
				location = lowest_location
				Stuck = StuckTestForward()
				if Stuck:
					Stuck = StuckTestForward()
					if Stuck():
						print("Arrived at staples")
						break
			elif lowest_height > 300:
				
				t = 1.5
			elif lowest_height > 270:
				location = highest_location
				t = 1
				lastRound = True
			if lowest_location == 0 and lowest_height == 0 and highest_location == 0 and highest_height == 0:
				TurnRight()
				time.sleep(0.25)
				Stop()
			if location < 400:	#Total width is 1280
				
				TurnLeft()
				time.sleep(0.15)
				Stop()
				MoveForward(400)
				time.sleep(t)
				Stop()
			if location > 480 and location != 1000:
			
				TurnRight()
				time.sleep(0.15)
				Stop()
				MoveForward(400)
				time.sleep(t)
				Stop()
			if location == 1000:
				
				Stop()
				MoveBackward(400)
				time.sleep(0.5)
				Stop()
				
			elif location > 400 and location < 480:
				
				MoveForward(600)
				time.sleep(t)
				Stop()
			if lastRound == True:
				print("Arrived at staples")
				break
	except Exception as e:
		print(f"Error in staplenavigation: {e}")

def GoToDepositZone(blue, blueSize): #Robot goes to deposit zone. Robot must start with the blue deposit zone marker in the camera frame
	t = 0
	location = 0
	try:
		while True:
			while True:
				location, height, highest_location, highest_height, average_x = ColorDetect(blue,blueSize)
				if height <230:
					Stop()
					print("Arrived at deposit zone")
					break
			
				if location < 400:	#Total width is 1280
					print("Turning Left")
					TurnLeft()
					time.sleep(0.1)
					Stop()
					#Turn(1,5)
				if location > 480 and location != 1000:
					print("Turning Right")
					TurnRight()
					time.sleep(0.1)
					Stop()
					#Turn(0,5)

				if location == 1000:
					print("Nothing detected")
					Stop()
					MoveBackward(400)
					time.sleep(0.5)
					Stop()
				
				elif location >= 400 and location < 480:
					print("Moving Forward")
					break
			location, height, highest_location, highest_height, average_x = ColorDetect(blue,blueSize)
			print(location)
			if height > 350:
			
				t = 2
				print("Deposit zone is far")
			elif height > 300:
				t = 1.5
				print("Deposit zone is medium distance")
			elif height > 230:
				t = 1
				print("Deposit zone is close")
			elif height <230:
				Stop()
				print("Arrived at deposit zone")
				break
			
			
			MoveForward(300)
			time.sleep(t)
			Stop()
	except Exception as e:
		print(f"Error in staplenavigation: {e}")

def PlaceNextToStaples(staples, staplesSize): #Robot goes to deposit zone. Robot must start with the blue deposit zone marker in the camera frame
	t = 0
	location = 0
	try:
		while True:
			count = 0
			while True:
				location, height, highest_location, highest_height, average_x = ColorDetect(staples,staplesSize)
				if height <230:
					Stop()
					print("Arrived at deposit zone")
					break
			
				if location < 400:	#Total width is 1280
					count += 1
					print("Turning Left")
					TurnLeft()
					time.sleep(0.1)
					Stop()
					#Turn(1,5)
				if location > 480 and location != 1000:
					count += 1
					print("Turning Right")
					TurnRight()
					time.sleep(0.1)
					Stop()
					#Turn(0,5)

				if location == 1000:
					print("Nothing detected")
					Stop()
					MoveBackward(400)
					time.sleep(0.5)
					Stop()
				
				elif location >= 400 and location < 480:
					count = 0
					print("Moving Forward")
					break
				if count > 4:
					count = 0
					print("Moving Forward")
					break
			location, height, highest_location, highest_height, average_x = ColorDetect(staples,staplesSize)
			print(highest_location)
			if height > 350:
			
				t = 2
				print("Deposit zone is far")
			elif height > 300:
				t = 1.5
				print("Deposit zone is medium distance")
			elif height > 230:
				t = 1
				location = highest_location
				print("Deposit zone is close")
			elif height <230:
				Stop()
				print("Arrived at deposit zone")
				break
			
			
			MoveForward(300)
			time.sleep(t)
			Stop()
	except Exception as e:
		print(f"Error in staplenavigation: {e}")



def PlaceOnTopOfStaples(staples, staplesSize): #Robot goes to deposit zone
	t = 0
	location = 0
	try:
		while True:
			count = 0
			while True:
				location, height, highest_location, highest_height, average_x = ColorDetect(staples,staplesSize)
				if height <230:
					Stop()
					print("Arrived at deposit zone")
					break
			
				if location < 400:	#Total width is 1280
					count += 1
					print("Turning Left")
					TurnLeft()
					time.sleep(0.1)
					Stop()
					#Turn(1,5)
				if location > 480 and location != 1000:
					count += 1
					print("Turning Right")
					TurnRight()
					time.sleep(0.1)
					Stop()
					#Turn(0,5)

				if location == 1000:
					print("Nothing detected")
					Stop()
					MoveBackward(400)
					time.sleep(0.5)
					Stop()
				
				elif location >= 400 and location < 480:
					count = 0
					print("Moving Forward")
					break
				if count > 4:
					count = 0
					print("Moving Forward")
					break
			location, height, highest_location, highest_height, average_x = ColorDetect(staples,staplesSize)
			print(highest_location)
			if height > 350:
			
				t = 2
				print("Deposit zone is far")
			elif height > 300:
				t = 1.5
				print("Deposit zone is medium distance")
			elif height > 250:
				t = 1
				location = highest_location
				print("Deposit zone is close")
			elif height <250:
				Stop()
				print("Arrived at deposit zone")
				break
			
			MoveForward(300)
			time.sleep(t)
			Stop()
	except Exception as e:
		print(f"Error in staplenavigation: {e}")

def GoToLeftSideOfPile(staples, staplesSize): #Robot goes to deposit zone
	t = 0
	location = 0
	try:
		while True:
			count = 0
			while True:
				lowest_X, lowest_Y, highest_X, highest_Y, average_x = StapleLineEndDetect(staples,staplesSize)
				if lowest_Y <230:
					Stop()
					print("Arrived at deposit zone")
					break
			
				if highest_X < 400:	#Total width is 1280
					count += 1
					print("Turning Left")
					TurnLeft()
					time.sleep(0.1)
					Stop()
					#Turn(1,5)
				if highest_X > 480 and highest_X != 1000:
					count += 1
					print("Turning Right")
					TurnRight()
					time.sleep(0.1)
					Stop()
					#Turn(0,5)

				if highest_X == 1000:
					print("Nothing detected")
					Stop()
					MoveBackward(400)
					time.sleep(0.5)
					Stop()
				
				elif highest_X >= 400 and location < 480:
					count = 0
					print("Moving Forward")
					break
				if count > 4:
					count = 0
					print("Moving Forward")
					break
				lowest_X, lowest_Y, highest_X, highest_Y, average_x = StapleLineEndDetect(staples,staplesSize)
			print(lowest_Y)
			if lowest_Y > 350:
			
				t = 2
				print("Deposit zone is far")
			elif lowest_Y > 300:
				t = 1.5
				print("Deposit zone is medium distance")
			elif lowest_Y > 250:
				t = 1
				#location = highest_location
				print("Deposit zone is close")
			elif lowest_Y <250:
				Stop()
				print("Arrived at deposit zone")
				break
			stuck = StuckTestForward()
			if stuck:
				print("stuck")
				break
			MoveForward(300)
			time.sleep(t)
			Stop()
	except Exception as e:
		print(f"Error in staplenavigation: {e}")


#Test Colors

staples = [[0, 0, 70],[126, 100, 90]]
staplesSize = 800

blue = [[105,100,40],[130,255,255]]
blueSize = 4000
#print(StuckTestForward())
#GoToDepositZone(blue, blueSize)
#TurnAndGoToStaples(staples,staplesSize)
#TurnAndGoToStaples(staples, staplesSize)
#print(ColorDetect(staples,staplesSize))

#GoToStaples(staples, staplesSize)
# ~ closeJaw()
# ~ PlaceNextToStaples(staples, staplesSize)
# ~ SmallScootTurn()
# ~ OpenJaw()
# ~ MoveForward()
# ~ time.sleep(0.2)
# ~ Stop()

# ~ closeJaw()
# ~ PlaceOnTopOfStaples(staples, staplesSize)
# ~ BothArmsDown()
# ~ MoveForward(400)
# ~ time.sleep(0.75)
# ~ Stop()
# ~ OpenJaw()
# ~ BothArmsUp()
# ~ MoveBackward(400)
# ~ time.sleep(1)
# ~ Stop()

