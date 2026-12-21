"""The Deep Space Link Agent: an LLM that plans and calls the telecom + astronomy tools."""

import json
import os

from dotenv import load_dotenv
from smolagents import LiteLLMModel, ToolCallingAgent, tool

import space
import telecom_tools as tt

load_dotenv() #reads LLM_API_KEY/ MODEL_ID from a local .env file if present
KM = 1000

@tool
def get_distance_from_earth(body: str, date: str = "") -> float:
    """Get the distance from Earth to a solar-system body or spacecraft, in kilometers.

    Args:
        body: Name of the body, e.g. 'mars', 'moon', 'jupiter', 'saturn', 'jwst'.
        date: Optional date in 'YYYY-MM-DD' format. Leave empty for right now.
    """

    return round(space.distance_from_earth_km(body, date or None), 1)


@tool
def compare_arq_protocols(distance_km: float, rate_bps: float, frame_bytes: int, ber: float, window: int) -> str:
    
    """Compare Stop-and-Wait, Go-Back-N and Selective Repeat ARQ on a link.
    Returns propagation delay, the parameter a, frame error probability, the window
    needed to keep the link full, and utilisation/throughput for each protocol as JSON.

    Args:
        distance_km: One-way link distance in kilometres.
        rate_bps: Link data rate in bits per second.
        frame_bytes: Frame size in bytes.
        ber: Bit error rate, e.g. 1e-6.
        window: Sliding window size (frames) used for Go-Back-N and Selective Repeat.
    """

    r = tt.analyse_link(distance_km * KM, rate_bps, frame_bytes * 8, ber, window)
    return json.dumps(r, indent=2)

@tool
def estimate_transfer_time(file_megabytes: float, throughput_bps: float, distance_km: float) -> str:
    """Estimate how long it takes to deliver a whole file over a link.

    Args:
        file_megabytes: File size in megabytes (MB).
        throughput_bps: Effective throughput in bits per second (from compare_arq_protocols).
        distance_km: One-way link distance in kilometres.
    """

    t_prop = tt.propagation_delay(distance_km * KM)
    seconds = tt.transfer_time(int(file_megabytes * 1e6), throughput_bps, t_prop)
    return f"{seconds:.1f} s (= {seconds / 3600:.2f} hours)"

@tool
def crc_demo(data_bits: str, generator: str) -> str:
    """Compute the CRC remainder for a bit string and show the transmitted codeword.

    Args:
        data_bits: Message bits, e.g. '1101011011'.
        generator: Generator polynomial bits, e.g. '10011' for x^4 + x + 1.
    """
    rem = tt.crc_remainder(data_bits, generator)
    return f"remainder={rem}, codeword={data_bits + rem}"

TOOLS = [get_distance_from_earth, compare_arq_protocols, estimate_transfer_time, crc_demo]

INSTRUCTIONS = (
    "You are a deep-space communications engineer and a friendly teacher. "
    "Always use the tools for numbers; never guess distances or utilisation. "
    "Explain the result using data-link-layer ideas (propagation delay, a, window size, ARQ). "
    "If the user leaves out a parameter, pick a sensible default and say which one you used "
    "(defaults: frame 1000 bytes, BER 1e-6, window 127)."
)

def build_agent() -> ToolCallingAgent:
    model = LiteLLMModel(
        model_id = os.getenv("MODEL_ID", "gemini/gemini-3.1-flash-lite"),
        api_key = os.getenv("LLM_API_KEY"),
    )
    return ToolCallingAgent(tools=TOOLS, model=model, instructions=INSTRUCTIONS, max_steps=8)

if __name__ == "__main__":
    agent = build_agent()
    print(agent.run("Why do real deep space missions not use plain Stop-and-Wait?dd"))
   