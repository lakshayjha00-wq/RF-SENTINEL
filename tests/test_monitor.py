import ctypes
import unittest
from unittest.mock import patch
from backend.acquisition.base import Reading
from backend.acquisition.native_wlan import GUID, Interface, Header, NativeWlan, decode_description, checked
from backend.monitor import summarize

class MonitorTests(unittest.TestCase):
    def reading(self,v,metric='rssi'):
        return Reading('Wi-Fi',metric,v,'dBm' if metric=='rssi' else '%','fixture',0)
    def test_layout(self):
        self.assertEqual(ctypes.sizeof(GUID),16)
        self.assertEqual(ctypes.sizeof(Interface),532)
        self.assertEqual(ctypes.sizeof(Header),8)
    def test_description(self):
        i=Interface(); i.description[0]=65
        self.assertEqual(decode_description(i.description),'A')
    def test_errors(self):
        with self.assertRaisesRegex(OSError,'5'): checked(5,'query')
    def test_saturation(self):
        r=summarize([self.reading(100,'signal_quality')]*30,30,30)
        self.assertEqual(r['quality_at_ceiling_fraction'],1)
        self.assertEqual(r['status'],'constant')
        self.assertIsNone(r['occupancy_estimate'])
        self.assertIsNone(r['physical_sample_rate_hz'])
    def test_variable(self):
        r=summarize([self.reading(-45),self.reading(-49)],3,1)
        self.assertEqual(r['mean'],-47)
        self.assertEqual(r['population_stddev'],2)
        self.assertEqual(r['distinct_values'],2)
        self.assertEqual(r['status'],'variable')
    def test_empty(self):
        self.assertEqual(summarize([],1,1)['status'],'no_readings')
    def test_read_native(self):
        n=NativeWlan.__new__(NativeWlan); n.description='test'
        with patch.object(n,'query',side_effect=[1,-42]):
            self.assertEqual(n.read().value,-42)
        with patch.object(n,'query',return_value=0):
            with self.assertRaises(OSError): n.read()
