"""Tests for GPS NMEA parser."""
from drivers.gps_driver import NMEAParser


def test_parse_gga_valid():
    sentence = "$GPGGA,123519,4807.038,N,01131.000,E,1,08,0.9,545.4,M,46.9,M,,*47"
    result = NMEAParser.parse_gga(sentence)
    assert result is not None
    assert abs(result['latitude'] - 48.1173) < 0.01
    assert abs(result['longitude'] - 11.5167) < 0.01
    assert abs(result['altitude'] - 545.4) < 0.1
    assert result['num_sats'] == 8
    assert result['fix_quality'] == 1


def test_parse_gga_no_fix():
    sentence = "$GPGGA,123519,4807.038,N,01131.000,E,0,00,99.9,,,,"
    result = NMEAParser.parse_gga(sentence)
    assert result is None  # fix_quality=0 means no fix


def test_parse_gga_invalid():
    result = NMEAParser.parse_gga("invalid sentence")
    assert result is None


def test_convert_coord_north():
    coord = NMEAParser._convert_coord("4807.038", "N")
    assert abs(coord - 48.1173) < 0.01


def test_convert_coord_south():
    coord = NMEAParser._convert_coord("3356.500", "S")
    assert coord < 0
    assert abs(coord + 33.9417) < 0.01


def test_convert_coord_west():
    coord = NMEAParser._convert_coord("11824.000", "W")
    assert coord < 0
    assert abs(coord + 118.4) < 0.01


def test_parse_vtg():
    sentence = "$GPVTG,054.7,T,034.4,M,005.5,N,010.2,K*48"
    result = NMEAParser.parse_vtg(sentence)
    assert result is not None
    assert abs(result['speed_over_ground'] - 2.83) < 0.1  # 5.5 knots -> m/s
    assert abs(result['course'] - 54.7) < 0.1
