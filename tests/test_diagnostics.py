import unittest
from unittest.mock import patch
from backend.acquisition.windows_wifi import parse_interfaces, parse_driver_info, get_reading
from backend.acquisition.linux_wifi import parse_link, band
from backend.acquisition.hardware_detector import csi_status, diagnose
from backend.acquisition.base import Reading

class Tests(unittest.TestCase):
    def test_windows(self):
        records = parse_interfaces('Name : Wi-Fi\nDescription : Intel AX210\nState : connected\nSignal : 76%\nSSID : Private\nBSSID : aa:bb:cc:dd:ee:ff\n')
        self.assertNotIn('ssid', records[0])
        self.assertEqual(get_reading(records[0]).value, 76)
        self.assertEqual(get_reading(records[0]).unit, '%')
    def test_windows_missing(self):
        self.assertIsNone(get_reading({'name':'Wi-Fi','state':'disconnected','signal':'90%'}))
        self.assertIsNone(get_reading({'name':'Wi-Fi','state':'connected','signal':'120%'}))
    def test_drivers(self):
        self.assertEqual(parse_driver_info('Interface name : Wi-Fi\nDriver : Intel AX200\nVersion : 23.1')[0]['version'],'23.1')
    def test_linux(self):
        self.assertEqual(parse_link('Connected to aa:bb:cc:dd:ee:ff (on wlan0)\n\tfreq: 5180\n\tsignal: -57 dBm')['rssi_dbm'],-57)
        self.assertNotIn('rssi_dbm',parse_link('Not connected.'))
        self.assertEqual(band(5955),'6 GHz')
    def test_csi_candidate(self):
        r=csi_status({'description':'Intel Wi-Fi 6E AX211'})
        self.assertEqual(r['status'],'candidate_unverified')
        self.assertFalse(r['verified_live_csi'])
        self.assertEqual(csi_status({'description':'Generic Wi-Fi'})['status'],'unknown')
    def test_unsupported(self):
        self.assertEqual(diagnose(system='Other')['mode'],'C')
    def test_mode_a(self):
        class Backend:
            def discover(self): return [{'name':'test','state':'connected','description':'AX210'}], []
            def read(self, interface): return Reading(interface,'rssi',-50,'dBm','test fixture',0)
        with patch('backend.acquisition.hardware_detector.probe',return_value={'successful_polls':2,'metric':'rssi'}):
            report=diagnose(system='Linux',backend=Backend())
        self.assertEqual(report['mode'],'A')
        self.assertIsNone(report['occupancy_estimate'])
        self.assertFalse(report['adapters'][0]['csi']['verified_live_csi'])
    def test_no_readings(self):
        class Backend:
            def discover(self): return [{'name':'test','state':'connected'}], []
            def read(self, interface): return None
        with patch('backend.acquisition.hardware_detector.probe',return_value={'successful_polls':0}):
            self.assertEqual(diagnose(system='Linux',backend=Backend())['mode'],'C')
    def test_multiple_interfaces(self):
        class Backend:
            def discover(self): return [{'name':'a','state':'connected'},{'name':'b','state':'connected'}], []
        self.assertIsNone(diagnose(system='Linux',backend=Backend())['selected_interface'])

if __name__=='__main__': unittest.main()
