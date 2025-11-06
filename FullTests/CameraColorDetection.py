#Based on: Color Detection with reTerminal and Pi camera with OpenCV from wiki.seeedstudio.com
#Modified by Adam Boyle
#7/25/2025
import cv2
import numpy as np
from picamera2 import Picamera2
from MovementCommands import *
import time

Your_color = "Grey"

# Initialize PiCamera
picam2 = Picamera2()
picam2.preview_configuration.main.size = (1280, 720) #width x height
picam2.preview_configuration.main.format = "RGB888"
picam2.preview_configuration.align()
picam2.configure("preview")


def detect_single_color(imageFrame, color_name, lower_range, upper_range, color_display, size): #color detection used in next function
    hsvFrame = cv2.cvtColor(imageFrame, cv2.COLOR_BGR2HSV)
    color_mask = cv2.inRange(hsvFrame, lower_range, upper_range)
    lowest_X = 0
    lowest_Y = 0
    highest_Y = 10000
    highest_X = 10000
    x_cordinates = []
    kernel = np.ones((5, 5), "uint8")
    color_mask = cv2.dilate(color_mask, kernel)
    result = cv2.bitwise_and(imageFrame, imageFrame, mask=color_mask)
    average_x = 0
    contours, hierarchy = cv2.findContours(color_mask, cv2.RETR_TREE, cv2.CHAIN_APPROX_SIMPLE)
    for pic, contour in enumerate(contours):
        area = cv2.contourArea(contour)
        if area > size:
            x, y, w, h = cv2.boundingRect(contour)
            imageFrame = cv2.rectangle(imageFrame, (x, y), (x + w, y + h), color_display, 2)
            cv2.putText(imageFrame, f"{color_name},{x},{y},{area}, Colour", (x, y), cv2.FONT_HERSHEY_SIMPLEX, 1.0, color_display)
            x_cordinates.append(x)
            if y > lowest_Y:
                lowest_Y = y
                #lowest_X = x
            if y < highest_Y:
                highest_Y = y
                #highest_X = x
            if x > lowest_X: #new 
                lowest_X = x #new 
            if x < highest_X: #new 
                highest_X = x #new 
    if len(x_cordinates) == 0:
        average_x = 1000
    else:
        average_x = sum(x_cordinates) / len(x_cordinates)
    return imageFrame, x, y, area, lowest_X, lowest_Y, highest_X, highest_Y, average_x
    
def stapleDetect(color,size):
	picam2.start()
	# Define your color range
	my_color_lower = np.array(color[0], np.uint8)
	my_color_upper = np.array(color[1], np.uint8)

	# Start a while loop
	count = 0
	x_cordinates = []
	try:
		while count < 20:
			count += 1
			im = picam2.capture_array()
			
			# Example: Detecting your specified color
			result_frame, x_cord, y_cord= detect_single_color(im, Your_color, my_color_lower, my_color_upper, (0, 255, 0), size)  # Change the color display accordingly
			#if y_cord > 300: #Hight detection limit. A higher number sets the barrier lower. This is meant to prevent the detection of other objects outside of the arena.
			x_cordinates.append(x_cord)
			
			# Program Termination
			cv2.imshow("Single Color Detection in Real-Time", result_frame)
			if cv2.waitKey(10) & 0xFF == ord('q'):
				picam2.stop()
				cv2.destroyAllWindows()
				break
		
	finally:
		picam2.stop()
		cv2.destroyAllWindows()
		if len(x_cordinates) == 0:
			average_x = 1000
		else:
			average_x = sum(x_cordinates) / len(x_cordinates)
		return(average_x)
		
def ColorDetect(color,size): 
#Input: nested array with the lower and upper HSV limits along with the minimum detection size
#Output: the x,y cordinates for the lowest and highest detected color in the frame
	picam2.start()
	# Define your color range
	my_color_lower = np.array(color[0], np.uint8)
	my_color_upper = np.array(color[1], np.uint8)

	# Start a while loop
	count = 0
	x_cordinates = []
	lowest_Y = 0
	lowest_X = 0
	highest_X = 0
	highest_Y = 0
	time.sleep(0.1)
	average_x = 0
	try:
		while count < 20:
			print("Checking Camera")
			count += 1
			im = picam2.capture_array()
			
			# Example: Detecting your specified color
			result_frame, x_cord, y_cord, area, lowest_X, lowest_Y, highest_X, highest_Y, average_x= detect_single_color(im, Your_color, my_color_lower, my_color_upper, (0, 255, 0), size)  # Change the color display accordingly
			#if y_cord > 300: #Hight detection limit. A higher number sets the barrier lower. This is meant to prevent the detection of other objects outside of the arena.
			
			
			# Program Termination
			cv2.imshow("Single Color Detection in Real-Time", result_frame)
			if lowest_X == 0 and lowest_Y == 0 and highest_X == 0 and highest_Y == 0: #double check nothing is detected
				picam2.stop()
				cv2.destroyAllWindows()
				time.sleep(0.25)
				picam2.start()
				cv2.imshow("Single Color Detection in Real-Time", result_frame)
				im = picam2.capture_array()
				# Example: Detecting your specified color
				result_frame, x_cord, y_cord, area, lowest_X, lowest_Y, highest_X, highest_Y= detect_single_color(im, Your_color, my_color_lower, my_color_upper, (0, 255, 0), size)  # Change the color display accordingly
			
			if cv2.waitKey(10) & 0xFF == ord('q'):
				picam2.stop()
				cv2.destroyAllWindows()
				break
		
	finally:
		picam2.stop()
		cv2.destroyAllWindows()
		#print(lowest_X, lowest_Y, highest_X, highest_Y)
		#print(lowest_X, lowest_Y, highest_X, highest_Y, average_x)
		return(lowest_X, lowest_Y, highest_X, highest_Y, average_x)



def StapleLineEndDetect(color,size): #detects line of staples in deposit zone and returns the location of the end of the line (where the robot should place its next batch of staples.
#Input: nested array with the lower and upper HSV limits along with the minimum detection size
#Output: the x,y cordinates for the lowest and highest detected color in the frame
	picam2.start()
	# Define your color range
	my_color_lower = np.array(color[0], np.uint8)
	my_color_upper = np.array(color[1], np.uint8)

	# Start a while loop
	count = 0
	x_cordinates = []
	lowest_Y = 0
	lowest_X = 0
	highest_X = 0
	highest_Y = 0
	time.sleep(0.1)
	average_x = 0
	try:
		while count < 20:
			print("Checking Camera")
			count += 1
			im = picam2.capture_array()
			
			# Example: Detecting your specified color
			result_frame, x_cord, y_cord, area, lowest_X, lowest_Y, highest_X, highest_Y, average_x= detect_single_color(im, Your_color, my_color_lower, my_color_upper, (0, 255, 0), size)  # Change the color display accordingly
			#if y_cord > 300: #Hight detection limit. A higher number sets the barrier lower. This is meant to prevent the detection of other objects outside of the arena.
			
			
			# Program Termination
			cv2.imshow("Single Color Detection in Real-Time", result_frame)
			if lowest_X == 0 and lowest_Y == 0 and highest_X == 0 and highest_Y == 0: #double check nothing is detected
				picam2.stop()
				cv2.destroyAllWindows()
				time.sleep(0.25)
				picam2.start()
				cv2.imshow("Single Color Detection in Real-Time", result_frame)
				im = picam2.capture_array()
				# Example: Detecting your specified color
				result_frame, x_cord, y_cord, area, lowest_X, lowest_Y, highest_X, highest_Y= detect_single_color(im, Your_color, my_color_lower, my_color_upper, (0, 255, 0), size)  # Change the color display accordingly
			
			if cv2.waitKey(10) & 0xFF == ord('q'):
				picam2.stop()
				cv2.destroyAllWindows()
				break
		
	finally:
		picam2.stop()
		cv2.destroyAllWindows()
		#print(lowest_X, lowest_Y, highest_X, highest_Y)
		#print(lowest_X, lowest_Y, highest_X, highest_Y, average_x)
		return(lowest_X, lowest_Y, highest_X, highest_Y, average_x)



#Trial color ranges

blue = [[105,100,40],[130,255,255]]
blueSize = 4000
#staples = [[90, 90, 90],[126, 126, 126]] old value
staples = [[0, 0, 70],[126, 100, 90]]
staplesSize = 800
#print(ColorDetect(staples,800))
