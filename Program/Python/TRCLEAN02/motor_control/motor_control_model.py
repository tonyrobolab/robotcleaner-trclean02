# --------------------------------------------------------------------------------
#   File        motor_control_model.py
#
#   Version     v0.1  2026.04.30  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
#   Import
# --------------------------------------------------------------------------------
from enum import IntEnum

from .serial_comm import SerialComm
from .wifi_comm import WifiComm
from .ble_comm import BleComm

MOTOR_LEFT = 1
MOTOR_RIGHT = 2

ROTATION_STOP = 0
ROTATION_FORWARD = 1
ROTATION_BACKWARD = 2

LEG_ROTATION0 = 0
LEG_ROTATION90 = 1

# --------------------------------------------------------------------------------
#   Class - Motor
# --------------------------------------------------------------------------------
class Motor:
    def __init__(self, ticks, index):        
        self.tick = ticks[0]
        self.tick_init = ticks[0]
        self.tick_min = ticks[1]
        self.tick_max = ticks[2]
        self.index = index        
        
    def set_tick(self, tick):
        self.tick = tick        
        
    def get_tick(self):
        return self.tick
 
    def get_tick_init(self):
        return self.tick_init

    def get_tick_min(self):
        return self.tick_min

    def get_tick_max(self):
        return self.tick_max
        
# --------------------------------------------------------------------------------
#   Class - MotorControlModel
# --------------------------------------------------------------------------------
class CommType(IntEnum):
    SERIAL = 1
    WIFI = 2
    BLE = 3
    
class MotorControlModel:
    def __init__(self):
        # Comm
        self.comm_type = None
        self.comm = None
        self.comm_serial = SerialComm()
        self.comm_wifi = WifiComm()
        self.comm_ble = BleComm()
        self.connected = False

        # Motors
        self.motors = []
        
        self.leg_rotation = LEG_ROTATION0

    # ----------------------------------------
    # Communication
    # ----------------------------------------
    def set_comm_type(self, comm_type):
        self.comm_type = comm_type
        if comm_type == CommType.SERIAL:
            self.comm = self.comm_serial
        elif comm_type == CommType.WIFI:
            self.comm = self.comm_wifi
        elif comm_type == CommType.BLE:
            self.comm = self.comm_ble
            
    def get_comm_type(self):
        return self.comm_type
    
    def connect(self, params):
        if self.comm is None:
            return False
        ret = self.comm.connect(params)
        if ret is True:
            self.connected = True
            return True
        else:
            self.connected = False
            return False            

    def disconnect(self):
        if self.comm is None:
            return False
        ret = self.comm.disconnect()
        if ret is True:
            self.connected = False
            return True
        else:            
            return False
 
    def is_connected(self):
        return self.connected

    # ----------------------------------------
    # Motor control
    # ----------------------------------------
    def add_motor(self, motor):
        self.motors.append(motor)

    def get_motor_cnt(self):
        return len(self.motors)

    def set_tick(self, index, tick):
        self.motors[index].set_tick(tick)
            
    def get_tick(self, index):
        return self.motors[index].get_tick()    
          
    def get_tick_init(self, index):
        return self.motors[index].get_tick_init()
        
    def get_tick_min(self, index):
        return self.motors[index].get_tick_min()

    def get_tick_max(self, index):
        return self.motors[index].get_tick_max()
        
    def rotate_all(self):
        # Set comm data
        data = [0xFF, 0xFF, len(self.motors)]
        for motor in self.motors:
            data.append(0xFF & motor.index)
            data.append(0xFF & (motor.tick >> 8))
            data.append(0xFF & motor.tick)

        print(data)

        # TX comm data
        if self.connected:
            self.comm.write(data)
            
    def rotate(self, index):
        # Set comm data
        data = [0xFF, 0xFF, 0x01]
        data.append(0xFF & index)
        data.append(0xFF & (self.motors[index].tick >> 8))
        data.append(0xFF & self.motors[index].tick)

        print(data)

        # TX comm data
        if self.connected:
            self.comm.write(data)

    # ----------------------------------------
    # Robot control
    # ----------------------------------------
    def set_dcmotor(self, motor, rotation, speed):
        if motor == MOTOR_LEFT:
            if rotation == ROTATION_STOP:
                self.set_tick(0, 0)
                self.set_tick(1, 0)
            elif rotation == ROTATION_FORWARD:
                self.set_tick(0, speed)
                self.set_tick(1, 0)
            elif rotation == ROTATION_BACKWARD:
                self.set_tick(0, 0)
                self.set_tick(1, speed)
        elif motor == MOTOR_RIGHT:
            if rotation == ROTATION_STOP:
                self.set_tick(2, 0)
                self.set_tick(3, 0)
            elif rotation == ROTATION_FORWARD:
                self.set_tick(2, speed)
                self.set_tick(3, 0)
            elif rotation == ROTATION_BACKWARD:
                self.set_tick(2, 0)
                self.set_tick(3, speed)

    def robot_stop(self):
        self.set_dcmotor(MOTOR_LEFT, ROTATION_STOP, 0)
        self.set_dcmotor(MOTOR_RIGHT, ROTATION_STOP, 0)
        self.rotate_all()
        
    def robot_moveforward(self, speed_left, speed_right):
        self.set_dcmotor(MOTOR_LEFT, ROTATION_FORWARD, speed_left)
        self.set_dcmotor(MOTOR_RIGHT, ROTATION_FORWARD, speed_right)
        self.rotate_all()

    def robot_movebackward(self, speed_left, speed_right):
        self.set_dcmotor(MOTOR_LEFT, ROTATION_BACKWARD, speed_left)
        self.set_dcmotor(MOTOR_RIGHT, ROTATION_BACKWARD, speed_right)
        self.rotate_all()  

    def robot_turnleft(self, speed):
        self.set_dcmotor(MOTOR_LEFT, ROTATION_BACKWARD, speed)
        self.set_dcmotor(MOTOR_RIGHT, ROTATION_FORWARD, speed)
        self.rotate_all()
        
    def robot_turnright(self, speed):        
        self.set_dcmotor(MOTOR_LEFT, ROTATION_FORWARD, speed)
        self.set_dcmotor(MOTOR_RIGHT, ROTATION_BACKWARD, speed)
        self.rotate_all()

    def robot_rotate_leg90(self):
        self.set_tick(4, 270)
        self.rotate(4)
        self.set_tick(5, 295)
        self.rotate(5)
        self.leg_rotation = LEG_ROTATION90
        
    def robot_rotate_leg0(self):
        self.set_tick(4, 480)
        self.rotate(4)
        self.set_tick(5, 110)       
        self.rotate(5)
        self.leg_rotation = LEG_ROTATION0
      
    def robot_is_leg_rotation0(self):
        if self.leg_rotation is LEG_ROTATION0:
            return True
        else:
            return False
       
      