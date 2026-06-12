# --------------------------------------------------------------------------------
#   File        wifi_comm.py
#
#   Version     1.0.0  2026.01.02  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
# Import
# --------------------------------------------------------------------------------
import socket

# --------------------------------------------------------------------------------
# Class - WifiComm
# --------------------------------------------------------------------------------
class WifiComm:
    def __init__(self):
        self.ip = None
        self.port = None
        self.comm = None
        self.connected = False

    def connect(self, params):
        try:
            self.ip = params[0]
            self.port = params[1]
            self.comm = socket.socket()
            self.comm.connect((self.ip, self.port))
            self.connected = True
            return True
        except:
            return False

    def disconnect(self):
        try:
            self.comm.close()
            self.connected = False
            return True
        except:
            return False

    def write(self, data):
        if self.connected:
            self.comm.send(bytearray(data))

    '''
    def write_text(self, data):
        if self.connected:
            self.comm.send(bytes(data, 'UTF-8'))

    def read(self):
        if self.connected:
            try:
                self.comm.settimeout(5.0)
                print(self.comm.recv(4096))
            except:
                print('Receive Timeout')

    def read_bytes(self, timeout):
        if self.connected:
            try:
                self.comm.settimeout(timeout)
                data = self.comm.recv(4096)
                return data
            except:
                print('Receive Timeout')
                return None

    def read_text(self):
        if self.connected:
            try:
                self.comm.settimeout(5.0)
                print(self.comm.recv(4096).decode('UTF-8'))                
            except:
                print('Receive Timeout')
    '''