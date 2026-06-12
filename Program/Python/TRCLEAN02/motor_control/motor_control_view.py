# --------------------------------------------------------------------------------
#   File        motor_control_view.py
#
#   Version     v0.1  2026.04.27  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
#   Import
# --------------------------------------------------------------------------------
import os
import time
from PySide6.QtWidgets import (
    QButtonGroup,
    QComboBox,
    QGroupBox,
    QHBoxLayout,    
    QLabel,
    QLineEdit,   
    QPushButton,
    QRadioButton,
    QSlider,
    QTabWidget,
    QVBoxLayout,
    QWidget
)
from PySide6.QtGui import QFont
from PySide6.QtCore import Qt

from .motor_control_model import CommType, Motor, MotorControlModel

# --------------------------------------------------------------------------------
#   Class - MotorControlView
# --------------------------------------------------------------------------------
GROUPBOX_WIDTH = 450

class MotorControlView(QWidget):    
    def __init__(self, model):
        super().__init__()        
        self.model = model
        self.motor_cnt = model.get_motor_cnt()
        self.init_ui()
        self.set_comm_type(CommType.SERIAL)

    def set_comm_type(self, comm_type):
        self.comm_type = comm_type
        self.model.set_comm_type(comm_type)
        if comm_type == CommType.SERIAL:
            self.setup_serial_groupbox.setEnabled(True)
            self.setup_wifi_groupbox.setEnabled(False)
            self.setup_ble_groupbox.setEnabled(False)
        elif comm_type == CommType.WIFI:
            self.setup_serial_groupbox.setEnabled(False)
            self.setup_wifi_groupbox.setEnabled(True)
            self.setup_ble_groupbox.setEnabled(False)            
        elif comm_type == CommType.BLE:
            self.setup_serial_groupbox.setEnabled(False)
            self.setup_wifi_groupbox.setEnabled(False)
            self.setup_ble_groupbox.setEnabled(True)

    def init_ui(self):
        # 'Setup' tab        
        setup_tab_layout = QVBoxLayout()
        self.setup_serial_groupbox = self.init_ui_setup_serial()
        self.setup_wifi_groupbox = self.init_ui_setup_wifi()
        self.setup_ble_groupbox = self.init_ui_setup_ble()
        #self.set_comm_enable()       
        setup_tab_layout.addWidget(self.init_ui_setup_comm(), 0, Qt.AlignTop)
        setup_tab_layout.addWidget(self.setup_serial_groupbox, 0, Qt.AlignTop)
        setup_tab_layout.addWidget(self.setup_wifi_groupbox, 0, Qt.AlignTop)
        setup_tab_layout.addWidget(self.setup_ble_groupbox, 0, Qt.AlignTop) 
        setup_tab_layout.addStretch()
        self.setup_tab = QWidget()
        self.setup_tab.setLayout(setup_tab_layout)
        
        # 'Motor' tab        
        self.tick_edits = []
        self.up_buttons = []
        self.down_buttons = []
        self.ok_buttons = []
        self.tick_sliders = []
        motor_tab_layout = QHBoxLayout()
        motor_tab_layout.addLayout(self.init_ui_motor())     
        self.motor_tab = QWidget()
        self.motor_tab.setLayout(motor_tab_layout)

        # 'Robot' tab
        robot_tab_layout = QVBoxLayout()
        robot_tab_layout.addWidget(self.init_ui_robot_control(), 0, Qt.AlignTop)
        robot_tab_layout.addStretch()
        self.robot_tab = QWidget()
        self.robot_tab.setLayout(robot_tab_layout)        
        
        # Set tabs
        self.tabs = QTabWidget()
        self.tabs.addTab(self.setup_tab, 'Setup')
        self.tabs.addTab(self.motor_tab, 'Motor')
        self.tabs.addTab(self.robot_tab, 'Robot')
        
        # Root layout
        root_layout = QVBoxLayout()
        root_layout.addWidget(self.tabs)
        self.setLayout(root_layout)
    
    def init_ui_setup_comm(self):
        # RadioButton
        self.comm_serial_radiobutton = QRadioButton("Serial")
        self.comm_wifi_radiobutton = QRadioButton("WiFi")
        self.comm_ble_radiobutton = QRadioButton("Bluetooth LE")        
        self.comm_serial_radiobutton.setChecked(True)

        # ButtonGroup
        self.comm_button_group = QButtonGroup()
        self.comm_button_group.addButton(self.comm_serial_radiobutton, CommType.SERIAL)
        self.comm_button_group.addButton(self.comm_wifi_radiobutton, CommType.WIFI)
        self.comm_button_group.addButton(self.comm_ble_radiobutton, CommType.BLE)
        self.comm_button_group.buttonClicked.connect(self.on_comm_type_clicked) 
        
        # Layout
        layout = QVBoxLayout()
        layout.addWidget(self.comm_serial_radiobutton)
        layout.addWidget(self.comm_wifi_radiobutton)
        layout.addWidget(self.comm_ble_radiobutton)
        
        # GroupBox        
        groupbox = QGroupBox('Comm Type')          
        groupbox.setLayout(layout)   
        groupbox.setFixedWidth(GROUPBOX_WIDTH)          
        
        return groupbox
        
    def init_ui_setup_serial(self):
        # Port
        self.setup_serial_port_label = QLabel('Port')
        self.setup_serial_port_combo = QComboBox()
        self.setup_serial_port_combo.addItems(['COM' + str(i) for i in range(1, 10)])
        self.setup_serial_port_combo.setCurrentText('COM5')        
        setup_serial_port_layout = QHBoxLayout()
        setup_serial_port_layout.addWidget(self.setup_serial_port_label)
        setup_serial_port_layout.addWidget(self.setup_serial_port_combo)       
           
        # Connect, Disconnect        
        self.setup_serial_connect_button = QPushButton('Connect')
        self.setup_serial_connect_button.clicked.connect(self.on_setup_connect_clicked)
        self.setup_serial_disconnect_button = QPushButton('Disconnect')
        self.setup_serial_disconnect_button.clicked.connect(self.on_setup_disconnect_clicked)
        setup_serial_connect_disconnect_layout = QHBoxLayout()
        setup_serial_connect_disconnect_layout.addWidget(self.setup_serial_connect_button)
        setup_serial_connect_disconnect_layout.addWidget(self.setup_serial_disconnect_button)

        # Layout
        layout = QVBoxLayout()
        layout.addLayout(setup_serial_port_layout)
        layout.addLayout(setup_serial_connect_disconnect_layout) 

        # GroupBox        
        groupbox = QGroupBox('Serial Setup')        
        groupbox.setLayout(layout)      
        groupbox.setFixedWidth(GROUPBOX_WIDTH)    

        return groupbox    
    
    def init_ui_setup_wifi(self):
        # IP, Port        
        self.setup_wifi_ip_label = QLabel('IP')
        self.setup_wifi_ip_edit = QLineEdit()
        self.setup_wifi_ip_edit.setText('192.168.200.100')
        self.setup_wifi_port_label = QLabel('Port')
        self.setup_wifi_port_edit = QLineEdit()
        self.setup_wifi_port_edit.setText('20000')      
        setup_wifi_ip_port_layout = QHBoxLayout()
        setup_wifi_ip_port_layout.addWidget(self.setup_wifi_ip_label)
        setup_wifi_ip_port_layout.addWidget(self.setup_wifi_ip_edit)       
        setup_wifi_ip_port_layout.addWidget(self.setup_wifi_port_label)
        setup_wifi_ip_port_layout.addWidget(self.setup_wifi_port_edit)   
    
        # Connect, Disconnect        
        self.setup_wifi_connect_button = QPushButton('Connect')
        self.setup_wifi_connect_button.clicked.connect(self.on_setup_connect_clicked)
        self.setup_wifi_disconnect_button = QPushButton('Disconnect')
        self.setup_wifi_disconnect_button.clicked.connect(self.on_setup_disconnect_clicked)
        setup_wifi_connect_disconnect_layout = QHBoxLayout()
        setup_wifi_connect_disconnect_layout.addWidget(self.setup_wifi_connect_button)
        setup_wifi_connect_disconnect_layout.addWidget(self.setup_wifi_disconnect_button)

        # Layout
        layout = QVBoxLayout()
        layout.addLayout(setup_wifi_ip_port_layout)
        layout.addLayout(setup_wifi_connect_disconnect_layout) 

        # GroupBox        
        groupbox = QGroupBox('WiFi Setup')        
        groupbox.setLayout(layout)      
        groupbox.setFixedWidth(GROUPBOX_WIDTH)    
         
        return groupbox    

    def init_ui_setup_ble(self):
        # Target name     
        self.setup_ble_target_name_label = QLabel('Target Name')
        self.setup_ble_target_name_edit = QLineEdit()
        self.setup_ble_target_name_edit.setText('TRCLEAN02')
        setup_ble_target_name_layout = QHBoxLayout()
        setup_ble_target_name_layout.addWidget(self.setup_ble_target_name_label)
        setup_ble_target_name_layout.addWidget(self.setup_ble_target_name_edit)        
        
        # Characteristic UUID 
        self.setup_ble_char_uuid_label = QLabel('Char UUID   ')
        self.setup_ble_char_uuid_edit = QLineEdit()
        self.setup_ble_char_uuid_edit.setText('dafbefbf-374b-45df-b829-1bea143c453b')
        setup_ble_char_uuid_layout = QHBoxLayout()
        setup_ble_char_uuid_layout.addWidget(self.setup_ble_char_uuid_label)
        setup_ble_char_uuid_layout.addWidget(self.setup_ble_char_uuid_edit)   
    
        # Connect, Disconnect        
        self.setup_ble_connect_button = QPushButton('Connect')
        self.setup_ble_connect_button.clicked.connect(self.on_setup_connect_clicked)
        self.setup_ble_disconnect_button = QPushButton('Disconnect')
        self.setup_ble_disconnect_button.clicked.connect(self.on_setup_disconnect_clicked)
        setup_ble_connect_disconnect_layout = QHBoxLayout()
        setup_ble_connect_disconnect_layout.addWidget(self.setup_ble_connect_button)
        setup_ble_connect_disconnect_layout.addWidget(self.setup_ble_disconnect_button)

        # Layout
        layout = QVBoxLayout()
        layout.addLayout(setup_ble_target_name_layout)
        layout.addLayout(setup_ble_char_uuid_layout)
        layout.addLayout(setup_ble_connect_disconnect_layout)        

        # GroupBox        
        groupbox = QGroupBox('BLE Setup')        
        groupbox.setLayout(layout)      
        groupbox.setFixedWidth(GROUPBOX_WIDTH)    

        return groupbox  

    def init_ui_motor(self):
        layout = QVBoxLayout()
        for i in range(0, self.motor_cnt):
            groupbox = QGroupBox(f'Motor {i + 1}')
            groupbox.setFixedWidth(GROUPBOX_WIDTH)
            groupbox.setFixedHeight(90)            
            motor_layout = QVBoxLayout()

            motor_hlayout1 = QHBoxLayout()            
            tick_label = QLabel('Tick')
            tick_lineedit = QLineEdit()
            tick_lineedit.setText('0')
            up_button = QPushButton('▲')
            down_button = QPushButton('▼')
            ok_button = QPushButton('OK')            
            motor_hlayout1.addWidget(tick_label)
            motor_hlayout1.addWidget(tick_lineedit)
            motor_hlayout1.addWidget(up_button)
            motor_hlayout1.addWidget(down_button)
            motor_hlayout1.addWidget(ok_button)
            motor_layout.addLayout(motor_hlayout1)
            
            motor_hlayout2 = QHBoxLayout()
            tick_slider = QSlider(Qt.Horizontal)
            tick_slider.setRange(self.model.get_tick_min(i), self.model.get_tick_max(i))
            tick_slider.setValue(self.model.get_tick_init(i))
            motor_hlayout2.addWidget(tick_slider)
            motor_layout.addLayout(motor_hlayout2)
            
            groupbox.setLayout(motor_layout)
            layout.addWidget(groupbox)

            self.tick_edits.append(tick_lineedit)
            self.up_buttons.append(up_button)
            self.down_buttons.append(down_button)
            self.ok_buttons.append(ok_button)
            self.tick_sliders.append(tick_slider)

            up_button.clicked.connect(lambda _, idx=i: self.on_motor_up_clicked(idx))
            down_button.clicked.connect(lambda _, idx=i: self.on_motor_down_clicked(idx))
            ok_button.clicked.connect(lambda _, idx=i: self.on_motor_ok_clicked(idx))
            tick_slider.valueChanged.connect(lambda value, idx=i: self.on_motor_slider_value_changed(idx, value))        
    
        layout.addStretch()
        return layout

    def init_ui_robot_control(self):
        robot_control_layout = QVBoxLayout()        
        
        font = QFont("Arial", 15)
        size = 65
        robot_control_layout1 = QHBoxLayout()
        robot_control_upleft_button = QPushButton('↖')
        robot_control_upleft_button.setFixedSize(size, size)
        robot_control_upleft_button.setFont(font)
        robot_control_up_button = QPushButton('↑')
        robot_control_up_button.setFixedSize(size, size)
        robot_control_up_button.setFont(font)
        robot_control_upright_button = QPushButton('↗')
        robot_control_upright_button.setFixedSize(size, size)
        robot_control_upright_button.setFont(font)
        robot_control_layout1.addWidget(robot_control_upleft_button)
        robot_control_layout1.addWidget(robot_control_up_button)
        robot_control_layout1.addWidget(robot_control_upright_button)
        robot_control_layout.addLayout(robot_control_layout1)
        
        robot_control_layout2 = QHBoxLayout()
        robot_control_left_button = QPushButton('←')
        robot_control_left_button.setFixedSize(size, size)
        robot_control_left_button.setFont(font)
        robot_control_stop1_button = QPushButton('⚫')
        robot_control_stop1_button.setFixedSize(size, size)
        robot_control_stop1_button.setFont(font)
        robot_control_right_button = QPushButton('→')
        robot_control_right_button.setFixedSize(size, size)
        robot_control_right_button.setFont(font)
        robot_control_layout2.addWidget(robot_control_left_button)
        robot_control_layout2.addWidget(robot_control_stop1_button)
        robot_control_layout2.addWidget(robot_control_right_button)
        robot_control_layout.addLayout(robot_control_layout2)
        
        robot_control_layout3 = QHBoxLayout()
        robot_control_downleft_button = QPushButton('↙')
        robot_control_downleft_button.setFixedSize(size, size)
        robot_control_downleft_button.setFont(font)
        robot_control_down_button = QPushButton('↓')
        robot_control_down_button.setFixedSize(size, size)
        robot_control_down_button.setFont(font)
        robot_control_downright_button = QPushButton('↘')
        robot_control_downright_button.setFixedSize(size, size)
        robot_control_downright_button.setFont(font)
        robot_control_layout3.addWidget(robot_control_downleft_button)
        robot_control_layout3.addWidget(robot_control_down_button)
        robot_control_layout3.addWidget(robot_control_downright_button)
        robot_control_layout.addLayout(robot_control_layout3)
        
        robot_control_groupbox = QGroupBox('Robot Control')        
        robot_control_groupbox.setLayout(robot_control_layout)      
        robot_control_groupbox.setFixedWidth(GROUPBOX_WIDTH)
        robot_control_groupbox.setFixedHeight(300)           

        '''
        robot_control_upleft_button.clicked.connect(lambda _, idx=100: self.on_robot_control_upleft_button(idx))
        robot_control_up_button.clicked.connect(lambda _, idx=101: self.on_robot_control_up_button(idx))
        robot_control_upright_button.clicked.connect(lambda _, idx=102: self.on_robot_control_upright_button(idx))
        robot_control_left_button.clicked.connect(lambda _, idx=103: self.on_robot_control_left_button(idx))
        robot_control_stop1_button.clicked.connect(lambda _, idx=104: self.on_robot_control_stop_button(idx))
        robot_control_right_button.clicked.connect(lambda _, idx=105: self.on_robot_control_right_button(idx))
        robot_control_downleft_button.clicked.connect(lambda _, idx=106: self.on_robot_control_downleft_button(idx))
        robot_control_down_button.clicked.connect(lambda _, idx=107: self.on_robot_control_down_button(idx))
        robot_control_downright_button.clicked.connect(lambda _, idx=108: self.on_robot_control_downright_button(idx))
        '''
        robot_control_up_button.pressed.connect(lambda: self.on_robot_control_up_button_pressed(100))
        robot_control_up_button.released.connect(lambda: self.on_robot_control_up_button_released(101))
        
        robot_control_down_button.pressed.connect(lambda: self.on_robot_control_down_button_pressed(102))
        robot_control_down_button.released.connect(lambda: self.on_robot_control_down_button_released(103))
        
        robot_control_left_button.pressed.connect(lambda: self.on_robot_control_left_button_pressed(104))
        robot_control_left_button.released.connect(lambda: self.on_robot_control_left_button_released(105))
        
        robot_control_right_button.pressed.connect(lambda: self.on_robot_control_right_button_pressed(106))
        robot_control_right_button.released.connect(lambda: self.on_robot_control_right_button_released(107))
        
        return robot_control_groupbox
        
    # ----------------------------------------
    # 'Setup' event
    # ----------------------------------------
    def on_comm_type_clicked(self, button):
        self.set_comm_type(self.comm_button_group.id(button))        

    def on_setup_connect_clicked(self):
        params = []
        if self.comm_type == CommType.SERIAL:
            port = self.setup_serial_port_combo.currentText()
            baud = 115200
            params.append(port)
            params.append(baud)            
        elif self.comm_type == CommType.WIFI:
            ip = self.setup_wifi_ip_edit.text().strip()
            port = int(self.setup_wifi_port_edit.text())
            params.append(ip)
            params.append(port)            
        elif self.comm_type == CommType.BLE:
            target_name = self.setup_ble_target_name_edit.text().strip()
            char_uuid = self.setup_ble_char_uuid_edit.text().strip()
            params.append(target_name)
            params.append(char_uuid)
        ret = self.model.connect(params)        
        if ret is True:
            print('Connect OK')
        else:
            print('Connect NG')
        
    def on_setup_disconnect_clicked(self):
        ret = self.model.disconnect()        
        if ret is True:
            print('Disconnect OK')
        else:
            print('Disconnect NG')        

    # ----------------------------------------
    # 'Motor' event
    # ----------------------------------------
    def on_motor_up_clicked(self, index):
        print('Motor' + str(index + 1)  + ' Up')
        value = int(self.tick_edits[index].text())
        value = value + 2
        self.model.set_tick(index, value)
        self.tick_edits[index].setText(str(value))
        self.tick_sliders[index].setValue(value)

    def on_motor_down_clicked(self, index):
        print('Motor' + str(index + 1)  + ' Down')
        value = int(self.tick_edits[index].text())
        value = value - 2
        self.model.set_tick(index, value)
        self.tick_edits[index].setText(str(value))
        self.tick_sliders[index].setValue(value)
    
    def on_motor_ok_clicked(self, index):    
        print('Motor' + str(index + 1)  + ' OK')
        value = int(self.tick_edits[index].text())
        self.model.set_tick(index, value)
        self.tick_sliders[index].setValue(value)
        
    def on_motor_slider_value_changed(self, index, value):
        print('Motor' + str(index + 1)  + ' Slider Value = ' + str(value))
        self.tick_edits[index].setText(str(value))
        self.model.set_tick(index, value)        
        self.model.rotate(index)
        
    # ----------------------------------------
    # 'Robot' event
    # ----------------------------------------
    def on_robot_control_up_button_pressed(self, index):
        print('Robot Control Up')
        if self.model.robot_is_leg_rotation0() is False:
            self.model.robot_rotate_leg0()
            time.sleep(0.5)
        self.model.robot_moveforward(4000, 4000)
    
    def on_robot_control_up_button_released(self, index):
        self.model.robot_stop()
        
    def on_robot_control_down_button_pressed(self, index):
        print('Robot Control Down')
        if self.model.robot_is_leg_rotation0() is False:
            self.model.robot_rotate_leg0()
            time.sleep(0.5)
        self.model.robot_movebackward(4000, 4000)
    
    def on_robot_control_down_button_released(self, index):
        self.model.robot_stop()

    def on_robot_control_left_button_pressed(self, index):
        print('Robot Control Left')
        if self.model.robot_is_leg_rotation0() is True:
            self.model.robot_rotate_leg90()
            time.sleep(0.5)
        self.model.robot_turnleft(4000)
    
    def on_robot_control_left_button_released(self, index):
        self.model.robot_stop()
        
    def on_robot_control_right_button_pressed(self, index):
        print('Robot Control Right')
        if self.model.robot_is_leg_rotation0() is True:
            self.model.robot_rotate_leg90()
            time.sleep(0.5)
        self.model.robot_turnright(4000)
    
    def on_robot_control_right_button_released(self, index):
        self.model.robot_stop()        
