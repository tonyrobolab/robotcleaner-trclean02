# --------------------------------------------------------------------------------
#   File        motor_control.py
#
#   Version     v0.1  2026.03.05  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
#   Import
# --------------------------------------------------------------------------------
import sys
from PySide6.QtWidgets import QMainWindow

from .motor_control_model import Motor, MotorControlModel
from .motor_control_view import MotorControlView

# --------------------------------------------------------------------------------
#   Class - MotorControl
# --------------------------------------------------------------------------------
class MotorControl(QMainWindow):
    def __init__(self, motor_cnt, motor_ticks, motor_index):
        super().__init__()
        
        # Set model
        self.model = MotorControlModel()
        for i in range(motor_cnt):
            self.model.add_motor(Motor(motor_ticks[i], motor_index[i]))

        # Set view
        self.view = MotorControlView(self.model)        
        
        # Set window
        self.setWindowTitle('Motor Control')
        
        # Set main widget
        self.setCentralWidget(self.view)
        self.setFixedSize(self.view.sizeHint().width(), self.view.sizeHint().height())
        
    def get_view(self):
        return self.view

        
    