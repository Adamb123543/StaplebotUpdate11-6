#Dynamixel Staplebot Controls
#By: Adam Boyle
#7/25/2025

#MOTORS:
#Front Grabber: 0

#Rear Right Wheel: 2
#Rear Left Wheel: 1

#Right Arm First: 3
#Right Arm Second: 4

#Left Arm First: 5
#Left Arm Second: 6

#Vertical Front Grabber: 7


from dynamixel_sdk import *
import os
import sys
import tty
import termios
import time
# Addresses and values setting up AX-12A (Do not change)
ADDR_CW_ANGLE_LIMIT       = 6
ADDR_CCW_ANGLE_LIMIT      = 8
ADDR_TORQUE_ENABLE        = 24
ADDR_MOVING_SPEED         = 32
ADDR_MX_GOAL_POSITION	  = 30
ADDR_MX_PRESENT_POSITION  = 36
ADDR_PRESENT_LOAD = 40
TORQUE_ENABLE = 1
TORQUE_DISABLE = 0
BAUDRATE     = 1000000
DEVICENAME   = '/dev/ttyUSB0' #USB Port to U2D2


ArmMotion = 250

portHandler = PortHandler(DEVICENAME)
packetHandler = PacketHandler(1.0)

portHandler.openPort()
portHandler.setBaudRate(BAUDRATE)


#----------------------------------------------------------------------------------

def OpenJaw(): #OPENS JAW AND TURNS OFF TORQUE
    DXL_IDJaw = 0
    DXL_MIN_POSITION_VALUE = 700
    DXL_MAX_POSITION_VALUE = 1000
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, DXL_IDJaw, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]

    index = 1
    # Move

    #print(f"Moving to position {dxl_goal_positions[index]}")
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])

    while True:
        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDJaw, ADDR_MX_PRESENT_POSITION)



        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goal_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
#Disable Torque
            packetHandler.write1ByteTxRx(portHandler, DXL_IDJaw, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            break

    packetHandler.write1ByteTxRx(portHandler, DXL_IDJaw, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)

#----------------------------------------------------------------------------------
def CloseJaw(): #CLOSES JAW LEADING TORQUE ON (does not work when there is something in the jaw preventing it from fully closing)
    DXL_IDJaw = 0
    DXL_MIN_POSITION_VALUE = 700
    DXL_MAX_POSITION_VALUE = 1000
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, DXL_IDJaw, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]

    index = 0
    # Move
        #print(f"Moving to position {dxl_goal_positions[index]}")
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])
    while True:
        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDJaw, ADDR_MX_PRESENT_POSITION)



        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goal_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
            break
#----------------------------------------------------------------------------------

def MoveForwardDistance(DistanceNeeded): #Move forward a given distance
    DXL_IDRightWheel = 2
    DXL_IDLeftWheel = 1
    LeftMotorSPEED = 800 # Clockwise: 0-1023		Counterclockwise: 1024-2047
    RightMotorSPEED = 1023 + LeftMotorSPEED
    #Right Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CCW_ANGLE_LIMIT, 0)
    #LeftWheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CCW_ANGLE_LIMIT, 0)

    # Enable torque
    #Right Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Left Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)



    LeftPosition, RightCommResult, RightError = packetHandler.read2ByteTxRx(portHandler, DXL_IDLeftWheel, 36)


    PreviousLeftPosition = LeftPosition
    TotalMotion = 0
    Delta = 0
    

    # Spin
    while TotalMotion < DistanceNeeded:
        LeftPosition, LeftCommResult, LeftError = packetHandler.read2ByteTxRx(portHandler, DXL_IDLeftWheel, 36)
        Delta = LeftPosition-PreviousLeftPosition
        if Delta < -100:
            Delta = 1
        TotalMotion += Delta
        PreviousLeftPosition = LeftPosition
        print("TotalMotion:", TotalMotion)
        #Right Wheel
        packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_MOVING_SPEED, RightMotorSPEED)
        #Left Wheel
        packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_MOVING_SPEED, LeftMotorSPEED)



    #Disable Torque
    if TotalMotion > DistanceNeeded:
        packetHandler.write1ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
        packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
        portHandler.closePort()
        print("Robot Stopped")

#----------------------------------------------------------------------------------

def MoveForward(speed): #Move forward(to stop must run Stop())
    DXL_IDRightWheel = 2
    DXL_IDLeftWheel = 1
    LeftMotorSPEED = speed # Clockwise: 0-1023		Counterclockwise: 1024-2047
    RightMotorSPEED = 1023 + LeftMotorSPEED
    #Right Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CCW_ANGLE_LIMIT, 0)
    #LeftWheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CCW_ANGLE_LIMIT, 0)

    # Enable torque
    #Right Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Left Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    

    # Spin
    #Right Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_MOVING_SPEED, RightMotorSPEED)
    #Left Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_MOVING_SPEED, LeftMotorSPEED)

#----------------------------------------------------------------------------------

def MoveBackward(speed): #Move backward(to top must run Stop())
    DXL_IDRightWheel = 2
    DXL_IDLeftWheel = 1
    RightMotorSPEED = speed # Clockwise: 0-1023		Counterclockwise: 1024-2047
    LeftMotorSPEED = 1023 + RightMotorSPEED
    #Right Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CCW_ANGLE_LIMIT, 0)
    #LeftWheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CCW_ANGLE_LIMIT, 0)

    # Enable torque
    #Right Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Left Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    

    # Spin
    #Right Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_MOVING_SPEED, RightMotorSPEED)
    #Left Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_MOVING_SPEED, LeftMotorSPEED)
    

#----------------------------------------------------------------------------------


def Stop(): #stops moving forward or backward
    DXL_IDRightWheel = 2
    DXL_IDLeftWheel = 1
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)

#----------------------------------------------------------------------------------

def TurnLeft(): #Move forward(to top must run Stop())
    DXL_IDRightWheel = 2
    DXL_IDLeftWheel = 1
    LeftMotorSPEED = 1023 + 300 # Clockwise: 0-1023		Counterclockwise: 1024-2047
    RightMotorSPEED = 1023 + 300
    #Right Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CCW_ANGLE_LIMIT, 0)
    #LeftWheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CCW_ANGLE_LIMIT, 0)

    # Enable torque
    #Right Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Left Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    

    # Spin
    #Right Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_MOVING_SPEED, RightMotorSPEED)
    #Left Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_MOVING_SPEED, LeftMotorSPEED)
    
#----------------------------------------------------------------------------------

def TurnRight(): #Move forward(to top must run Stop())
    DXL_IDRightWheel = 2
    DXL_IDLeftWheel = 1
    LeftMotorSPEED = 300 # Clockwise: 0-1023		Counterclockwise: 1024-2047
    RightMotorSPEED = 300
    #Right Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_CCW_ANGLE_LIMIT, 0)
    #LeftWheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_CCW_ANGLE_LIMIT, 0)

    # Enable torque
    #Right Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Left Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    

    # Spin
    #Right Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightWheel, ADDR_MOVING_SPEED, RightMotorSPEED)
    #Left Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftWheel, ADDR_MOVING_SPEED, LeftMotorSPEED)
    
#----------------------------------------------------------------------------------
def closeJaw(): #Closes jaw using velocity control. This fixes the issues with code caused by the jaw not being able to fully close when position control is used 
    
    #position 1000: jaw is open
    #position 700: jaw fully closed
    
    DXL_IDJAW = 0
    
    
    JawSPEED = 1023+350 # Clockwise: 0-1023		Counterclockwise: 1024-2047
    
    #LeftWheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJAW, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJAW, ADDR_CCW_ANGLE_LIMIT, 0)

    # Enable torque
    #Left Wheel
    packetHandler.write1ByteTxRx(portHandler, DXL_IDJAW, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    

    #Left Wheel
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJAW, ADDR_MOVING_SPEED, JawSPEED)
    time.sleep(1)
    dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(portHandler, DXL_IDJAW, ADDR_MX_PRESENT_POSITION)
    if dxl_present_position > 745: #jaws can't close fully: there is material in the jaws
        return True
    else:
        return False #jaws fully closed, no material detected
#----------------------------------------------------------------------------------
def RightArmUp(): #OPENS JAW AND TURNS OFF TORQUE
    DXL_IDRightArm2 = 4
    DXL_IDRightArm1 = 3

    DXL_MIN_POSITION_VALUE = 460 - ArmMotion #Down
    DXL_MAX_POSITION_VALUE = 560 #up
    DXL_MOVING_STATUS_THRESHOLD = 20
    
    ShoulderPosition = 190

    
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CW_ANGLE_LIMIT, 150)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CCW_ANGLE_LIMIT, 240)
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

    index = 1
    # Move

    #print(f"Moving to position {dxl_goal_positions[index]}")
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])
    
    dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_MX_GOAL_POSITION, ShoulderPosition)

    while True:
        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDRightArm2, ADDR_MX_PRESENT_POSITION)



        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goal_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
#Disable Torque
            packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            break

    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)


#----------------------------------------------------------------------------------
def RightArmDown(): #CLOSES JAW LEADING TORQUE ON
    DXL_IDRightArm2 = 4
    DXL_IDRightArm1 = 3
    DXL_MIN_POSITION_VALUE = 460 - ArmMotion #Down
    DXL_MAX_POSITION_VALUE = 460 #up
    ShoulderPosition = 190
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CW_ANGLE_LIMIT, 150)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CCW_ANGLE_LIMIT, 240)
    
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    

    index = 0
    # Move
        #print(f"Moving to position {dxl_goal_positions[index]}")
    
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])
    dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_MX_GOAL_POSITION, ShoulderPosition)

    while True:
        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDRightArm2, ADDR_MX_PRESENT_POSITION)

        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goal_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
            break

#----------------------------------------------------------------------------------
def LeftArmUp(): #OPENS JAW AND TURNS OFF TORQUE
    DXL_IDLeftArm2 = 6
    DXL_IDLeftArm1 = 5

    DXL_MIN_POSITION_VALUE = 440 #up
    DXL_MAX_POSITION_VALUE = DXL_MIN_POSITION_VALUE + ArmMotion #down
    DXL_MOVING_STATUS_THRESHOLD = 20
    ShoulderPosition = 815

    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CW_ANGLE_LIMIT, 775)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CCW_ANGLE_LIMIT, 850)
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

    index = 0
    # Move

    #print(f"Moving to position {dxl_goal_positions[index]}")
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])

    dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_MX_GOAL_POSITION, ShoulderPosition)


    while True:
        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDLeftArm2, ADDR_MX_PRESENT_POSITION)



        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goal_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
#Disable Torque
            packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            break

    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)


#----------------------------------------------------------------------------------
def LeftArmDown(): #Puts Left Arm Down
    DXL_IDLeftArm2 = 6
    DXL_IDLeftArm1 = 5
    DXL_MIN_POSITION_VALUE = 540 #up
    DXL_MAX_POSITION_VALUE = DXL_MIN_POSITION_VALUE + ArmMotion #down
    ShoulderPosition = 815
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CW_ANGLE_LIMIT, 775)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CCW_ANGLE_LIMIT, 850)
    
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    

    index = 1
    # Move
        #print(f"Moving to position {dxl_goal_positions[index]}")
    
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])
    dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_MX_GOAL_POSITION, ShoulderPosition)

    while True:
        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDLeftArm2, ADDR_MX_PRESENT_POSITION)

        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goal_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
            break
#----------------------------------------------------------------------------------

def BothArmsDown(): #both arms go down at the same time
    DXL_IDLeftArm2 = 6
    DXL_IDLeftArm1 = 5
    DXL_IDRightArm2 = 4
    DXL_IDRightArm1 = 3
    DXL_MIN_POSITION_VALUE_LEFT = 540 #up
    DXL_MAX_POSITION_VALUE_LEFT = DXL_MIN_POSITION_VALUE_LEFT + ArmMotion #down
    DXL_MIN_POSITION_VALUE_RIGHT = 460 - ArmMotion #Down
    DXL_MAX_POSITION_VALUE_RIGHT = 460 #up
    ShoulderPositionLEFT = 815
    ShoulderPositionRIGHT = 190
    DXL_MOVING_STATUS_THRESHOLD = 20
#Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    #Left
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_LEFT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_LEFT)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CW_ANGLE_LIMIT, 775)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CCW_ANGLE_LIMIT, 850)
    
    #Right
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_RIGHT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_RIGHT)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CW_ANGLE_LIMIT, 150)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CCW_ANGLE_LIMIT, 240)
    
    
#Enable torque
    #Left
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsLEFT = [DXL_MIN_POSITION_VALUE_LEFT, DXL_MAX_POSITION_VALUE_LEFT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Right
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsRIGHT = [DXL_MIN_POSITION_VALUE_RIGHT, DXL_MAX_POSITION_VALUE_RIGHT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    
#Move    
    #Left
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsLEFT[1])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionLEFT)
    #Right
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsRIGHT[0])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionRIGHT)
    
    StartTime = time.time() #timer to detect stalling
    
    while True:
        dxl_present_position_left, dxl_comm_result_left, dxl_error_left = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDLeftArm2, ADDR_MX_PRESENT_POSITION)
        dxl_present_position_right, dxl_comm_result_right, dxl_error_right = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDRightArm2, ADDR_MX_PRESENT_POSITION)

        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goa,l_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positionsLEFT[1] - dxl_present_position_left) < DXL_MOVING_STATUS_THRESHOLD and abs(dxl_goal_positionsRIGHT[0] - dxl_present_position_right) < DXL_MOVING_STATUS_THRESHOLD:
            break
        if time.time() - StartTime > 1:
            print("Arm Motors Stalled?")
            packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            break
    

#----------------------------------------------------------------------------------

def BothArmsUp(): #both arms go up at the same time
    DXL_IDLeftArm2 = 6
    DXL_IDLeftArm1 = 5
    DXL_IDRightArm2 = 4
    DXL_IDRightArm1 = 3
    DXL_MIN_POSITION_VALUE_LEFT = 540 #up
    DXL_MAX_POSITION_VALUE_LEFT = DXL_MIN_POSITION_VALUE_LEFT + ArmMotion #down
    DXL_MIN_POSITION_VALUE_RIGHT = 460 - ArmMotion #Down
    DXL_MAX_POSITION_VALUE_RIGHT = 460 #up
    ShoulderPositionLEFT = 815
    ShoulderPositionRIGHT = 190
    DXL_MOVING_STATUS_THRESHOLD = 20
#Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    #Left
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_LEFT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_LEFT)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CW_ANGLE_LIMIT, 775)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CCW_ANGLE_LIMIT, 850)
    
    #Right
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_RIGHT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_RIGHT)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CW_ANGLE_LIMIT, 150)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CCW_ANGLE_LIMIT, 240)
    
    
#Enable torque
    #Left
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsLEFT = [DXL_MIN_POSITION_VALUE_LEFT, DXL_MAX_POSITION_VALUE_LEFT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Right
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsRIGHT = [DXL_MIN_POSITION_VALUE_RIGHT, DXL_MAX_POSITION_VALUE_RIGHT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    
#Move    
    #Left
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsLEFT[0])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionLEFT)
    #Right
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsRIGHT[1])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionRIGHT)

    while True:
        dxl_present_position_left, dxl_comm_result_left, dxl_error_left = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDLeftArm2, ADDR_MX_PRESENT_POSITION)
        dxl_present_position_right, dxl_comm_result_right, dxl_error_right = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDRightArm2, ADDR_MX_PRESENT_POSITION)

        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goa,l_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positionsLEFT[0] - dxl_present_position_left) < DXL_MOVING_STATUS_THRESHOLD and abs(dxl_goal_positionsRIGHT[1] - dxl_present_position_right) < DXL_MOVING_STATUS_THRESHOLD:
            dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionLEFT)
            dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionRIGHT)
            break
    


#----------------------------------------------------------------------------------
def MoveArmsRight(): #Moves arms left
    RightShoulder = 3
    LeftShoulder = 5
    distance = 115
    DXL_MIN_POSITION_VALUE = 190-distance 
    DXL_MAX_POSITION_VALUE = 190+distance 
    
    LeftDXL_MIN_POSITION_VALUE = 815-80 #up
    LeftDXL_MAX_POSITION_VALUE = 815+80 #down
    
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CW_ANGLE_LIMIT, LeftDXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CCW_ANGLE_LIMIT, LeftDXL_MAX_POSITION_VALUE)
    
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, RightShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    packetHandler.write1ByteTxRx(portHandler, LeftShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]
    
    Leftdxl_goal_positions = [LeftDXL_MIN_POSITION_VALUE, LeftDXL_MAX_POSITION_VALUE]

    
    counter = 0
    index = 1
    # Move
        #print(f"Moving to position {dxl_goal_positions[index]}")
    

    while True:
        dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])
        dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_MX_GOAL_POSITION, Leftdxl_goal_positions[index])

        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(portHandler, RightShoulder, ADDR_MX_PRESENT_POSITION)

        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
            break

#----------------------------------------------------------------------------------

def MoveArmsLeft(): #Moves arms left
    RightShoulder = 3
    LeftShoulder = 5
    distance = 115
    DXL_MIN_POSITION_VALUE = 190-distance 
    DXL_MAX_POSITION_VALUE = 190+distance 
    
    LeftDXL_MIN_POSITION_VALUE = 815-80 #up
    LeftDXL_MAX_POSITION_VALUE = 815+80 #down
    
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CW_ANGLE_LIMIT, LeftDXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CCW_ANGLE_LIMIT, LeftDXL_MAX_POSITION_VALUE)
    
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, RightShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    packetHandler.write1ByteTxRx(portHandler, LeftShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]
    
    Leftdxl_goal_positions = [LeftDXL_MIN_POSITION_VALUE, LeftDXL_MAX_POSITION_VALUE]

    
    index = 0
    # Move
        #print(f"Moving to position {dxl_goal_positions[index]}")
    

    while True:
        dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])
        dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_MX_GOAL_POSITION, Leftdxl_goal_positions[index])

        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(portHandler, RightShoulder, ADDR_MX_PRESENT_POSITION)

        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
            break
            
            
#----------------------------------------------------------------------------------

def ScootTurnLeft():
    TurnLeft()
    MoveArmsRight()
    BothArmsDown()
    MoveArmsLeft()
    BothArmsUp()
    Stop()
#----------------------------------------------------------------------------------

def ScootTurnRight():
    TurnRight()
    MoveArmsLeft()
    BothArmsDown()
    MoveArmsRight()
    BothArmsUp()
    Stop()
    
#----------------------------------------------------------------------------------

def SmallScootTurnRight():
    Stop()
    BothArmsDown()
    MoveArmsRight()
    BothArmsUp()
    Stop()
    
#----------------------------------------------------------------------------------
def SmallScootTurnLeft():
    Stop()
    BothArmsDown()
    MoveArmsLeft()
    BothArmsUp()
    Stop()

#----------------------------------------------------------------------------------

def BackAndForth(): #Moves arms back and forth
    RightShoulder = 3
    LeftShoulder = 5
    DXL_MIN_POSITION_VALUE = 190-80 
    DXL_MAX_POSITION_VALUE = 190+80 
    
    LeftDXL_MIN_POSITION_VALUE = 815-80 #up
    LeftDXL_MAX_POSITION_VALUE = 815+80 #down
    
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CW_ANGLE_LIMIT, LeftDXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CCW_ANGLE_LIMIT, LeftDXL_MAX_POSITION_VALUE)
    
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, RightShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    packetHandler.write1ByteTxRx(portHandler, LeftShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]
    
    Leftdxl_goal_positions = [LeftDXL_MIN_POSITION_VALUE, LeftDXL_MAX_POSITION_VALUE]

    
    counter = 0
    index = 1
    # Move
        #print(f"Moving to position {dxl_goal_positions[index]}")
    

    while True:
        dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])
        dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_MX_GOAL_POSITION, Leftdxl_goal_positions[index])

        while True:
            dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(portHandler, RightShoulder, ADDR_MX_PRESENT_POSITION)

            if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
                counter +=1
                break
            
        time.sleep(1)
        index = 1-index
        if counter == 3:
            break
        
        

#----------------------------------------------------------------------------------



def VerticalJawDown(): #OPENS JAW AND TURNS OFF TORQUE
    DXL_IDJaw = 7
    DXL_MIN_POSITION_VALUE = 170
    DXL_MAX_POSITION_VALUE = 365
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, DXL_IDJaw, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]

    index = 0
    # Move

    #print(f"Moving to position {dxl_goal_positions[index]}")
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])

    while True:
        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDJaw, ADDR_MX_PRESENT_POSITION)



        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goal_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
#Disable Torque
            packetHandler.write1ByteTxRx(portHandler, DXL_IDJaw, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            break

    packetHandler.write1ByteTxRx(portHandler, DXL_IDJaw, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)

#----------------------------------------------------------------------------------
def VerticalJawUp(): #CLOSES JAW LEADING TORQUE ON
    DXL_IDJaw = 7
    DXL_MIN_POSITION_VALUE = 170
    DXL_MAX_POSITION_VALUE = 365
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, DXL_IDJaw, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]

    index = 1
    # Move
        #print(f"Moving to position {dxl_goal_positions[index]}")
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDJaw, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])
    while True:
        dxl_present_position, dxl_comm_result, dxl_error = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDJaw, ADDR_MX_PRESENT_POSITION)



        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goal_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positions[index] - dxl_present_position) < DXL_MOVING_STATUS_THRESHOLD:
            break


#----------------------------------------------------------------------------------

def BothArmsDownBack(): #both arms go down at the same time
    DXL_IDLeftArm2 = 6
    DXL_IDLeftArm1 = 5
    DXL_IDRightArm2 = 4
    DXL_IDRightArm1 = 3
    DXL_MIN_POSITION_VALUE_LEFT = 540 #up
    DXL_MAX_POSITION_VALUE_LEFT = 1000 #Downbackposition 265
    DXL_MIN_POSITION_VALUE_RIGHT = 965 #Downbackposition 765
    DXL_MAX_POSITION_VALUE_RIGHT = 460 #up
    ShoulderPositionLEFT = 815
    ShoulderPositionRIGHT = 190
    DXL_MOVING_STATUS_THRESHOLD = 20
#Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    #Left
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_LEFT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_LEFT)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_CCW_ANGLE_LIMIT, 1023)
    
    #Right
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_RIGHT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_RIGHT)
    
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CW_ANGLE_LIMIT, 0)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_CCW_ANGLE_LIMIT, 1023)
    
    
#Enable torque
    #Left
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsLEFT = [DXL_MIN_POSITION_VALUE_LEFT, DXL_MAX_POSITION_VALUE_LEFT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Right
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsRIGHT = [DXL_MIN_POSITION_VALUE_RIGHT, DXL_MAX_POSITION_VALUE_RIGHT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    
#Move    
    #Left
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsLEFT[0])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionLEFT)
    #Right
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsRIGHT[1])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionRIGHT)

#----------------------------------------------------------------------------------

def ScootForwardShoulderPositionOne(): #Moves arms back and forth
    RightShoulder = 3
    LeftShoulder = 5
    DXL_MIN_POSITION_VALUE = 110
    DXL_MAX_POSITION_VALUE = 160
    
    LeftDXL_MIN_POSITION_VALUE = 940 #up
    LeftDXL_MAX_POSITION_VALUE = 1023 #down
    
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CW_ANGLE_LIMIT, LeftDXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CCW_ANGLE_LIMIT, LeftDXL_MAX_POSITION_VALUE)
    
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, RightShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    packetHandler.write1ByteTxRx(portHandler, LeftShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]
    
    Leftdxl_goal_positions = [LeftDXL_MIN_POSITION_VALUE, LeftDXL_MAX_POSITION_VALUE]

    
    index = 0
    # Move
        #print(f"Moving to position {dxl_goal_positions[index]}")
    

    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_MX_GOAL_POSITION, dxl_goal_positions[index])
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_MX_GOAL_POSITION, Leftdxl_goal_positions[index])

       

#----------------------------------------------------------------------------------

def ScootForwardShoulderPositionTwo(): #Moves arms back and forth
    RightShoulder = 3
    LeftShoulder = 5
    DXL_MIN_POSITION_VALUE = 50
    DXL_MAX_POSITION_VALUE = 0
    
    LeftDXL_MIN_POSITION_VALUE = 950 #up
    LeftDXL_MAX_POSITION_VALUE = 1023 #down
    
    DXL_MOVING_STATUS_THRESHOLD = 20
    # Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_CCW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE)
    
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CW_ANGLE_LIMIT, LeftDXL_MIN_POSITION_VALUE)
    packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_CCW_ANGLE_LIMIT, LeftDXL_MAX_POSITION_VALUE)
    
    # Enable torque
    packetHandler.write1ByteTxRx(portHandler, RightShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    packetHandler.write1ByteTxRx(portHandler, LeftShoulder, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)

    dxl_goal_positions = [DXL_MIN_POSITION_VALUE, DXL_MAX_POSITION_VALUE]
    
    Leftdxl_goal_positions = [LeftDXL_MIN_POSITION_VALUE, LeftDXL_MAX_POSITION_VALUE]

    
    index = 1
    # Move
        #print(f"Moving to position {dxl_goal_positions[index]}")
    

    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, RightShoulder, ADDR_MX_GOAL_POSITION, dxl_goal_positions[1])
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, LeftShoulder, ADDR_MX_GOAL_POSITION, Leftdxl_goal_positions[index])

       

#----------------------------------------------------------------------------------

def BothArmsDownScoot(): #both arms go down at the same time for scooting forwards
    DXL_IDLeftArm2 = 6
    DXL_IDLeftArm1 = 5
    DXL_IDRightArm2 = 4
    DXL_IDRightArm1 = 3
    DXL_MIN_POSITION_VALUE_LEFT = 440 #up
    DXL_MAX_POSITION_VALUE_LEFT = 1023
    DXL_MIN_POSITION_VALUE_RIGHT = 0 #Down
    DXL_MAX_POSITION_VALUE_RIGHT = 460 #up
    DXL_MOVING_STATUS_THRESHOLD = 20
#Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    #Left
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_LEFT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_LEFT)
    
    
    #Right
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_RIGHT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_RIGHT)
    
    
    
#Enable torque
    #Left
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsLEFT = [DXL_MIN_POSITION_VALUE_LEFT, DXL_MAX_POSITION_VALUE_LEFT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Right
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsRIGHT = [DXL_MIN_POSITION_VALUE_RIGHT, DXL_MAX_POSITION_VALUE_RIGHT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    
#Move    
    #Left
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsLEFT[1])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionLEFT)
    #Right
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsRIGHT[0])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionRIGHT)
    
    StartTime = time.time() #timer to detect stalling
    
    while True:
        dxl_present_position_left, dxl_comm_result_left, dxl_error_left = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDLeftArm2, ADDR_MX_PRESENT_POSITION)
        dxl_present_position_right, dxl_comm_result_right, dxl_error_right = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDRightArm2, ADDR_MX_PRESENT_POSITION)

        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goa,l_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positionsLEFT[1] - dxl_present_position_left) < DXL_MOVING_STATUS_THRESHOLD and abs(dxl_goal_positionsRIGHT[0] - dxl_present_position_right) < DXL_MOVING_STATUS_THRESHOLD:
            break
        if time.time() - StartTime > 1:
            print("Arm Motors Stalled?")
            packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            break
    
def BothArmsUpScoot(): #both arms go down at the same time for scooting forwards
    DXL_IDLeftArm2 = 6
    DXL_IDLeftArm1 = 5
    DXL_IDRightArm2 = 4
    DXL_IDRightArm1 = 3
    DXL_MIN_POSITION_VALUE_LEFT = 540 #up
    DXL_MAX_POSITION_VALUE_LEFT = 1023
    DXL_MIN_POSITION_VALUE_RIGHT = 0 #Down
    DXL_MAX_POSITION_VALUE_RIGHT = 460 #up
    DXL_MOVING_STATUS_THRESHOLD = 20
#Setting Limits of 0 puts motor in wheel mode. Non-zero limits put motor in joint mode
    #Left
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_LEFT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_LEFT)
    
    
    #Right
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CW_ANGLE_LIMIT, DXL_MIN_POSITION_VALUE_RIGHT)
    packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_CCW_ANGLE_LIMIT, DXL_MAX_POSITION_VALUE_RIGHT)
    
    
    
#Enable torque
    #Left
    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsLEFT = [DXL_MIN_POSITION_VALUE_LEFT, DXL_MAX_POSITION_VALUE_LEFT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    #Right
    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    dxl_goal_positionsRIGHT = [DXL_MIN_POSITION_VALUE_RIGHT, DXL_MAX_POSITION_VALUE_RIGHT]

    packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_ENABLE)
    
#Move    
    #Left
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsLEFT[0])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionLEFT)
    #Right
    dxl_comm_result, dxl_error = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_MX_GOAL_POSITION, dxl_goal_positionsRIGHT[1])
    #dxl_comm_resultShoulder, dxl_errorShoulder = packetHandler.write2ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_MX_GOAL_POSITION, ShoulderPositionRIGHT)
    
    StartTime = time.time() #timer to detect stalling
    
    while True:
        dxl_present_position_left, dxl_comm_result_left, dxl_error_left = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDLeftArm2, ADDR_MX_PRESENT_POSITION)
        dxl_present_position_right, dxl_comm_result_right, dxl_error_right = packetHandler.read2ByteTxRx(
            portHandler, DXL_IDRightArm2, ADDR_MX_PRESENT_POSITION)

        #print(f"[ID:{DXL_IDJaw}] GoalPos:{dxl_goa,l_positions[index]}  PresPos:{dxl_present_position}")
        if abs(dxl_goal_positionsLEFT[1] - dxl_present_position_left) < DXL_MOVING_STATUS_THRESHOLD and abs(dxl_goal_positionsRIGHT[0] - dxl_present_position_right) < DXL_MOVING_STATUS_THRESHOLD:
            break
        if time.time() - StartTime > 1:
            print("Arm Motors Stalled?")
            packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            packetHandler.write1ByteTxRx(portHandler, DXL_IDLeftArm1, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm2, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            packetHandler.write1ByteTxRx(portHandler, DXL_IDRightArm1, ADDR_TORQUE_ENABLE, TORQUE_DISABLE)
            break
    
def ScootForward(): #Scoots Robot Forward
    ScootForwardShoulderPositionOne()
    BothArmsDownScoot()
    ScootForwardShoulderPositionTwo()
    BothArmsUpScoot()
    BothArmsUp()

def ScootBackward(): #Scoots Robot Forward
    ScootForwardShoulderPositionTwo()
    BothArmsDownScoot()
    ScootForwardShoulderPositionOne()
    BothArmsUpScoot()
    BothArmsUp()
