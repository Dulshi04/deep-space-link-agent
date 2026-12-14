import math
from telecom_tools import utilisation, crc_remainder, crc_check, frame_error_prob, analyse_link, propagation_delay, frame_time
#from simulate import simulate_utilisation


def test_stop_and_wait_textbook():
    # a = 0.5 -> U = 1 / (1 + 1) = 0.5
    assert math.isclose(utilisation("stop_and_wait", 0.5), 0.5)


def test_sliding_window_full_pipe():
    # W = 7 >= 2a+1 = 5 -> link fully used when error free
    assert utilisation("go_back_n", 2, 7) == 1
    assert math.isclose(utilisation("selective_repeat", 2, 3), 3 / 5)


def test_crc_lecture_example():
    # Classic example: data 1101011011, generator 10011 -> remainder 1110
    assert crc_remainder("1101011011", "10011") == "1110"
    assert crc_check("11010110111110", "10011")
    assert not crc_check("11010110111111", "10011")


def test_frame_error_prob():
    assert math.isclose(frame_error_prob(1e-6, 1000), 1 - (1 - 1e-6) ** 1000)


# def test_simulation_matches_theory():
#     a, w, p = 10.0, 8, 0.05
#     for proto in ("stop_and_wait", "selective_repeat"):
#         sim = simulate_utilisation(proto, a, w, p)
#         assert abs(sim - utilisation(proto, a, w, p)) < 0.02


# def test_mars_link_shape():
#     r = analyse_link(225e9, 2e6, 8000, 1e-7, 1024)
#     assert r["protocols"]["stop_and_wait"]["utilisation"] < 0.001
#     assert r["window_needed_for_full_pipe"] > 100_000


def test_my_day1_mars_calculation():
    # Values I worked out by hand on Day 1
    t_prop = propagation_delay(2e11)   # 2 x 10^8 km = 2 x 10^11 m
    t_frame = frame_time(8000, 2e6)    # L = 8000 bits, R = 2 Mbps
    a = t_prop / t_frame

    assert math.isclose(t_prop, 667.1, rel_tol=1e-3)      # about 667 s (11 min)
    assert math.isclose(t_frame, 0.004)                   # 4 ms
    assert math.isclose(a, 166_782, rel_tol=1e-3)
    assert math.isclose(utilisation("stop_and_wait", a), 3.0e-6, rel_tol=1e-2)  # about 0.0003 %
