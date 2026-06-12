# --------------------------------------------------------------------------------
#   File        ble_comm.py
#
#   Version     1.0.0  2026.04.30  Tony Kwon
#                   Initial revision
# --------------------------------------------------------------------------------

# --------------------------------------------------------------------------------
# Import
# --------------------------------------------------------------------------------
import asyncio
from bleak import BleakScanner, BleakClient
from PySide6.QtCore import QThread
import time

# --------------------------------------------------------------------------------
# Global Defines
# --------------------------------------------------------------------------------
#TARGET_NAME = "ESP32-C3-SuperMini"
#CHAR_UUID = "beb5483e-36e1-4688-b7f5-ea07361b26a8" 

# --------------------------------------------------------------------------------
# Class - BleWorker
# --------------------------------------------------------------------------------
class BleWorker(QThread):
    def __init__(self):
        super().__init__()
        self.client = None
        self.target_name = None
        self.char_uuid = None
        self.loop = asyncio.new_event_loop()

    def run(self):
        asyncio.set_event_loop(self.loop)
        self.loop.run_forever()

    async def _connect_logic(self):
        print('Scan...')
        try:
            device = await BleakScanner.find_device_by_filter(lambda d, ad: d.name and d.name == self.target_name, timeout=5.0)

            if not device:
                print("Can't found device")
                return

            self.client = BleakClient(device, mtu_size=512)
            await self.client.connect()
            
            if self.client.is_connected:
                print(f"Connected: {device.name}")
        except Exception as e:
            self.status_signal.emit(f"Connection Error: {str(e)}")

    async def _write(self, data):
        if self.client and self.client.is_connected:
            try:
                await self.client.write_gatt_char(self.char_uuid, bytearray(data))
            except Exception as e:
                pass
        else:
            pass

    def connect_device(self, target_name, char_uuid):
        self.target_name = target_name
        self.char_uuid = char_uuid
        asyncio.run_coroutine_threadsafe(self._connect_logic(), self.loop)

    def stop(self):
        self.loop.call_soon_threadsafe(self.loop.stop)
        
    def write(self, data):
        asyncio.run_coroutine_threadsafe(self._write(data), self.loop)
        
# --------------------------------------------------------------------------------
# Class - BleComm
# --------------------------------------------------------------------------------
class BleComm:
    def __init__(self):
        self.ble_worker = BleWorker()
        self.ble_worker.start()        

    def connect(self, params):
        target_name = params[0]
        char_uuid = params[1]
        self.ble_worker.connect_device(target_name, char_uuid)
        time.sleep(5)
        if self.ble_worker.client.is_connected is True:
            return True
        else:
            return False

    def disconnect(self):
        self.ble_worker.stop()
        self.ble_worker.wait()        
        return True

    def write(self, data):
        self.ble_worker.write(data)
