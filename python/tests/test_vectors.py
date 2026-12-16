import json, os, sys, unittest
from datetime import datetime
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
import dubai_sunlight as s

V = json.load(open(os.path.join(HERE, "..", "..", "tests", "vectors.json")))


def close(a, b, tol=1e-7):
    if a is None or b is None:
        return a is b
    return abs(a - b) <= tol * max(1.0, abs(b))


def utc(x):
    return datetime.fromisoformat(x.replace("Z", "+00:00"))


def test_position():
    for v in V["position"]:
        p = s.sun_position(utc(v["utc"]), v["lat"], v["lon"])
        for k in ("altitude", "azimuth", "declination", "equation_of_time", "distance_au"):
            assert close(p[k], v[k]), (v, k, p[k])


def test_times():
    for v in V["times"]:
        r = s.sun_times(*v["date"])
        for k in v:
            if k != "date":
                assert close(r[k], v[k]), (v, k, r[k])


def test_clear_sky():
    for v in V["clear_sky"]:
        r = s.dubai_clear_sky(v["zenith"], v["month"])
        for k in ("dni", "dhi", "ghi"):
            assert close(r[k], v[k]), (v, k)


def test_wall_sun():
    for v in V["wall_sun"]:
        r = s.wall_sun(utc(v["utc"]), v["wall"])
        assert r["sun_on_wall"] == v["sun_on_wall"]
        for k in ("altitude", "azimuth", "beam", "sky", "ground", "total"):
            assert close(r[k], v[k]), (v, k)


def test_reach():
    for v in V["reach"]:
        r = s.sun_reach(v["altitude"], v["azimuth"], v["wall_azimuth"], sill=v["sill"], head=v["head"], overhang=v["overhang"])
        assert r["in_room"] == v["in_room"]
        for k in ("near", "far", "glass_sunlit"):
            assert close(r[k], v[k]), (v, k)


def test_directions_and_physics():
    for v in V["directions"]:
        assert s.direction_azimuth(v["name"]) == v["azimuth"]
        assert s.direction_name(v["azimuth"]) == v["name"]
    # June solstice: sun rises north of east and sets north of west, so north walls get sun
    t = s.sun_times(2027, 6, 21)
    assert t["sunrise_azimuth"] < 90 and t["sunset_azimuth"] > 270
    # December: never on a north wall
    t = s.sun_times(2027, 12, 21)
    assert t["sunrise_azimuth"] > 90 and t["sunset_azimuth"] < 270
    try:
        s.direction_azimuth("X")
        assert False
    except s.SunlightError:
        pass


class SharedVectors(unittest.TestCase):
    def test_position(self): test_position()
    def test_times(self): test_times()
    def test_clear_sky(self): test_clear_sky()
    def test_wall_sun(self): test_wall_sun()
    def test_reach(self): test_reach()
    def test_directions_and_physics(self): test_directions_and_physics()


if __name__ == "__main__":
    unittest.main()
