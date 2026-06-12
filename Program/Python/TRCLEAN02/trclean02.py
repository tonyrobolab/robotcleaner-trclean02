# --------------------------------------------------------------------------------
#   File        trclean02.py
#
#   Version     v0.1  2026.06.12  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
#   Import
# --------------------------------------------------------------------------------
import sys
from PySide6.QtWidgets import (
    QApplication,
)
from motor_control.motor_control import MotorControl

# --------------------------------------------------------------------------------
#   Run
# --------------------------------------------------------------------------------
if __name__ == '__main__':
    # Set configuration data
    motor_cnt = 6
    motor_ticks = [
        #Init   Min     Max
        [0,     0,      4095],    
        [0,     0,      4095], 
        [0,     0,      4095],
        [0,     0,      4095],
        [0,     50,      700],
        [0,     50,      700]
    ]
    motor_index = [
        0, 
        1,
        2,
        3,
        4,
        5
    ]

    # Init application
    app = QApplication(sys.argv)
    control = MotorControl(motor_cnt, motor_ticks, motor_index)
    control.show()
    sys.exit(app.exec())
