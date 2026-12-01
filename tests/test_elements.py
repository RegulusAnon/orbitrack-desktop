import json

import pytest

from orbitrack_core.orbit.elements import (
    ElementParseError,
    detect_format,
    omm_to_satrec,
    omm_to_tle,
    parse_elements,
    tle_checksum,
)

from .conftest import FAKE_STATIONS, ISS_TLE


def test_tle_checksum():
    line1 = ISS_TLE.splitlines()[1]
    assert tle_checksum(line1) == int(line1[68])


def test_parse_3le():
    [rec] = parse_elements(ISS_TLE)
    assert rec["NORAD_CAT_ID"] == 25544
    assert rec["OBJECT_NAME"] == "ISS (ZARYA)"
    assert rec["OBJECT_ID"] == "1998-067A"
    assert rec["EPOCH"].startswith("2019-12-09T")
    assert rec["INCLINATION"] == pytest.approx(51.6439)
    assert rec["MEAN_MOTION"] == pytest.approx(15.50103472, rel=1e-8)


def test_parse_2le_and_round_trip():
    lines = ISS_TLE.splitlines()[1:]
    [rec] = parse_elements("\n".join(lines))
    assert rec["OBJECT_NAME"] == "NORAD 25544"
    l1, l2 = omm_to_tle(rec)
    # Exported orbital fields match the original line 2.
    assert l2[8:63] == lines[1][8:63]


def test_bad_checksum_rejected_in_strict_mode():
    lines = ISS_TLE.splitlines()
    corrupted = lines[1][:68] + str((int(lines[1][68]) + 1) % 10)
    text = "\n".join([lines[0], corrupted, lines[2]])
    with pytest.raises(ElementParseError):
        parse_elements(text)
    assert parse_elements(text, strict=False)


def test_parse_omm_json_and_csv():
    recs = parse_elements(json.dumps(FAKE_STATIONS))
    assert [r["NORAD_CAT_ID"] for r in recs] == [25544, 101500]
    header = ",".join(FAKE_STATIONS[0].keys())
    row = ",".join(str(v) for v in FAKE_STATIONS[0].values())
    csv_text = f"{header}\n{row}\n"
    assert detect_format(csv_text) == "csv"
    [rec] = parse_elements(csv_text)
    assert rec["MEAN_MOTION"] == 15.5


def test_six_digit_catalog_number_supported():
    rec = parse_elements(json.dumps(FAKE_STATIONS[1]))[0]
    sat = omm_to_satrec(rec)
    assert sat.satnum == 101500
    assert omm_to_tle(rec) is not None  # Alpha-5 covers up to 339999
    big = dict(rec, NORAD_CAT_ID=400000)
    assert omm_to_tle(big) is None


def test_invalid_inputs():
    with pytest.raises(ElementParseError):
        parse_elements("")
    with pytest.raises(ElementParseError):
        parse_elements("hello world")
    with pytest.raises(ElementParseError):
        parse_elements(json.dumps({"OBJECT_NAME": "X"}))
