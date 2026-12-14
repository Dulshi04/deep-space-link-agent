"""Data link layer maths: delay, ARQ utilisation, throughput and CRC.

Formulas follow the EN2054 syllabus (Stallings / Forouzan notation):
    a = T_prop / T_frame
    P = 1 - (1 - BER)^L          (probability a frame of L bits has an error)
"""

import math

SPEED_OF_LIGHT = 299_792_458  # m/s

def propagation_delay(distance_m: float, speed_mps: float = SPEED_OF_LIGHT) -> float:
   """One-way propagation delay in seconds."""
   return distance_m / speed_mps

def frame_time(frame_bits: int, rate_bps: float) -> float:
   """Time to push one frame onto the link (transmission delay)."""
   return frame_bits / rate_bps

def frame_error_prob(ber: float, frame_bits: int) -> float:
    """Probability that at least one bit in the frame is in error."""
    return 1 - (1 - ber) ** frame_bits

def utilisation(protocol : str, a: float, window: int = 1, p: float = 0.0) -> float:
   """Link utilisation U (0..1) for 'stop_and_wait', 'go_back_n' or selective_repeat' ARQ protocols."""
   protocol = protocol.lower().replace("-", "_").replace(" ", "_")
   full_pipe = window >= 2 * a + 1 #can the window keep the link busy for a whole round trip?

   if protocol == "stop_and_wait":
        return (1 - p) / (1 + 2 * a)
   if protocol == "selective_repeat":
        if full_pipe:
            return (1-p)
        else:
            return window * (1 - p) / (2 * a + 1)
   if protocol == "go_back_n":
        if full_pipe:
            return (1 - p) / (1 + 2 * a * p)
        return window * (1-p) / ((2 * a +1) *(1 - p + window * p))
   raise ValueError(f"Unknown protocol '{protocol}'")

def analyse_link(distance_m : float, rate_bps : float, frame_bits : int, ber : float, window : int ) -> dict:

    """Compare all 3 ARQ schemes on the link. Return a dict with results."""
    t_prop = propagation_delay(distance_m)
    t_frame = frame_time(frame_bits, rate_bps)
    a = t_prop / t_frame
    p = frame_error_prob(ber, frame_bits)
    results = {
        "propagation_delay_s": t_prop,
        "frame_time_s": t_frame,
        "a": a,
        "frame_error_prob": p,
        "window_needed_for_full_pipe": math.ceil(2 * a + 1),
        "protocols" :{},
    }

    for proto in ("stop_and_wait", "go_back_n", "selective_repeat"):
         w = 1 if proto == "stop_and_wait" else window
         u = utilisation(proto, a, w, p)
         results["protocols"][proto] = {"window" : w, "utilisation" : u, "throughput_bps" : u * rate_bps}
    return results

def transfer_time(file_bytes: int, throughput_bps: float, t_prop: float) ->float:
    """Rough time to deliver a whole file: data time + one last propagation delay."""
    return file_bytes * 8 / throughput_bps + t_prop

# ----CRC (mod-2 long division) ----
def crc_remainder(data_bits: str, generator: str) -> str:
    """ return the CRC remainder (r = lenlen(generator)-1 bits) for a bit string """
    r = len(generator) - 1
    bits = list(data_bits + "0" * r)
    for i in range(len(data_bits)):
        if bits[i] == "1":
            for j,g in enumerate(generator):
                bits[i + j] = "0" if bits[i+j] == g else "1"
    return "".join(bits[-r:])

def crc_check(codeword: str, generator: str) -> bool:
    """True if the received codeword has zero remainder (no error detected)."""
    r = len(generator) - 1
    return crc_remainder(codeword[:-r], generator) == codeword[-r:]