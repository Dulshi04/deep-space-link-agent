"""Gradio web app + MCP server for the Deep Space Link Agent."""
import gradio as gr 
import spaces
import space
import telecom_tools as tt
from agent import build_agent
from simulate import plot_utilisation

agent = build_agent()

@spaces.GPU(duration=1)
def _zerogpu_placeholder():
    return None

def chat(message, history):
    """Chat with the agent (not exposed as an MCP tool)."""
    try:
        return str(agent.run(message, reset=True))
    except Exception as e:  # show errors (e.g. rate limits) in the chat instead of crashing
        return f"Sorry, the agent hit an error: {e}"

def link_calculator(body: str, rate_kbps: float, frame_bytes: int, ber: float, window: int):
    """Compare Stop-and-Wait, Go-Back-N and Selective Repeat ARQ for a link from Earth to a body.

    Args:
        body: Destination, e.g. 'mars', 'moon', 'jupiter', 'jwst'.
        rate_kbps: Link data rate in kilobits per second.
        frame_bytes: Frame size in bytes.
        ber: Bit error rate, e.g. 1e-6.
        window: Sliding window size in frames.
    """
    d_km = space.distance_from_earth_km(body)
    r = tt.analyse_link(d_km * 1000, rate_kbps * 1000, int(frame_bytes) * 8, ber, int(window))
    rows = [[p.replace("_", " ").title(), v["window"], f"{v['utilisation']:.6f}", f"{v['throughput_bps']/1000:.3f}"]
            for p, v in r["protocols"].items()]
    summary = (f"**Distance:** {d_km:,.0f} km  |  **One-way delay:** {r['propagation_delay_s']:,.1f} s  |  "
               f"**a = {r['a']:,.0f}**  |  **Window for a full pipe:** {r['window_needed_for_full_pipe']:,} frames")
    img = plot_utilisation(r["a"], r["frame_error_prob"], min(max(int(window) * 2, int(r["window_needed_for_full_pipe"] * 1.5), 10), 1_000_000))
    return summary, rows, img

def crc(data_bits: str, generator: str) -> str:
    """Compute the CRC remainder and codeword for a message.

    Args:
        data_bits: Message bits, e.g. '1101011011'.
        generator: Generator polynomial bits, e.g. '10011'.
    """
    rem = tt.crc_remainder(data_bits, generator)
    return f"Remainder: {rem}\nCodeword sent: {data_bits + rem}"

with gr.Blocks(title="Deep Space Link Agent") as demo:
    gr.Markdown("# 🛰️ Deep Space Link Agent\nAsk how data-link-layer protocols cope with interplanetary distances.")
    with gr.Tab("Ask the agent"):
        gr.ChatInterface(
            chat,
            examples=["Perseverance must send a 20 MB image at 2 Mbps today. Which ARQ protocol and window should it use?",
                      "Why is Stop-and-Wait fine for a Wi-Fi link but terrible for the Moon?",
                      "Compute the CRC for 1101011011 with generator 10011."],
                      api_visibility="private"
        )
    with gr.Tab("Link calculator"):
        with gr.Row():
            body = gr.Dropdown(space.PLANETS + ["jwst"], value="mars", label="Destination")
            rate = gr.Number(2000, label="Rate (kbps)")
            frame = gr.Number(1000, label="Frame (bytes)")
            ber = gr.Number(1e-6, label = "BER")
            win = gr.Number(127, label="Window W")

        go = gr.Button("Analyse", variant="primary")
        summary = gr.Markdown()
        table = gr.Dataframe(headers=["Protocol", "W", "Untilisation", "Throughput (kbps)"])
        plot = gr.Image(label="Utilisationvs. window size")
        go.click(link_calculator, [body, rate, frame, ber, win], [summary, table, plot])
    with gr.Tab("CRC"):
        bits = gr.Textbox("1101011011", label="Data bits")
        gen = gr.Textbox("10011", label="Generator")
        out = gr.Textbox(label="Result")
        gr.Button("Compute CRC").click(crc, [bits, gen], out)

if __name__ == "__main__":
    demo.launch(mcp_server=True)