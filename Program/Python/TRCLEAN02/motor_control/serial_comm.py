# --------------------------------------------------------------------------------
#   File        serial_comm.py
#
#   Version     v0.1  2025.11.05  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
#   Import
# --------------------------------------------------------------------------------
import serial

# --------------------------------------------------------------------------------
#   Class - SerialComm
# --------------------------------------------------------------------------------
class SerialComm:
    def __init__(self):
        self.ser = None

    def connect(self, params):
        try:
            port = params[0]
            baud = params[1]
            self.ser = serial.Serial(port, baud, timeout=1)
            return True
        except:
            return False

    def disconnect(self):
        try:
            self.ser.close()
            self.ser = None
            return True
        except:
            return False

    def write(self, data):
        self.ser.write(bytearray(data))

