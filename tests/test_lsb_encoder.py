import sys
import os
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

import unittest
from lsb_encoder import text2bin, int2bin, channelVal_LSB, trackString, update_pixel

class TestLSBEncoder(unittest.TestCase):

    # test text2bin
    def test_text2bin_single_character(self):
        self.assertEqual(text2bin("A"), "01000001")

    def test_text2bin_space(self):
        self.assertEqual(text2bin(" "), "00100000")

    def test_text2bin_multiple_characters(self):
        self.assertEqual(text2bin("AB"), "0100000101000010")

    # test int2bin
    def test_in2bin_zero(self):
        self.assertEqual(int2bin(0), "00000000")
        
    def test_int2bin_255(self):
        # 255 is the maximum pixel value
        self.assertEqual(int2bin(255), "11111111")

    def test_int2bin_always_8_bits(self):
        # Should always return exactly 8 characters
        self.assertEqual(len(int2bin(5)), 8)

    # test trackString
    def test_trackString_moves_forward(self):
        self.assertEqual(trackString("01000001", 1), "1000001")
        
    def test_trackString_empty(self):
        # When we've used all bits, should return empty string
        self.assertEqual(trackString("0", 1), "")

    # test_chabbelVal_LSB
    def test_channelVal_LSB_set_to_1(self):
        # Any even number with LSB set to 1 should become odd
        result = channelVal_LSB(254, "1")
        self.assertEqual(result % 2, 1)  # should be odd
        
    def test_channelVal_LSB_set_to_0(self):
        # Any odd number with LSB set to 0 should become even
        result = channelVal_LSB(255, "0")
        self.assertEqual(result % 2, 0)  # should be even



if __name__ == "__main__":
    unittest.main()


