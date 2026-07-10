import random
import sys
sys.path.append('..')
from sensors.base_sensor import BaseSensor
from config import TOPICS, SENSOR_INTERVALS, SENSOR_RANGES

class LightSensor(BaseSensor):
    def __init__(self):
        super().__init__(
            sensor_id='LIGHT_01',
            topic=TOPICS['sensors']['light'],
            interval=SENSOR_INTERVALS['light']
        )
        self.min_val, self.max_val = SENSOR_RANGES['light']
    
    def read_value(self):
        # Utilise random.randint pour générer un entier (0-1000 lux)
        return random.randint(int(self.min_val), int(self.max_val))
    
    def get_unit(self):
        return 'lux'

if __name__ == '__main__':
    sensor = LightSensor()
    sensor.start()