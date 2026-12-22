---
title: Deep Space Link Agent
emoji: 🛰️
colorFrom: indigo
colorTo: purple
sdk: gradio
sdk_version: 6.33.0
python_version: "3.12.12"
app_file: app.py
pinned: false
tags:
  - mcp-server
  - agents
  - telecommunications
---

# 🛰️ Deep Space Link Agent

An AI agent that answers questions about sending data across the Solar System.
It uses **real planetary distances** (astropy) and **data link layer theory**
(Stop-and-Wait, Go-Back-N and Selective Repeat ARQ, CRC) through tool calls,
and exposes the same tools as an **MCP server**.

**Live demo:** https://huggingface.co/spaces/Dulshi/deep-space-link-agent

![Screenshot 5](images/5.png)
![Screenshot 6](images/6.png)
![Screenshot 7](images/7.png)
![Screenshot 8](images/8.png)

## Why this is interesting
At long distance (eg: distance between earth and mars) the one-way delay is minutes, so a = T_prop / T_frame is
in the hundreds of thousands. Stop-and-Wait uses well under 0.01% of the link,
and a sliding window needs a window of hundreds of thousands of frames to keep it full.

## Architecture
User -> Gradio chat -> smolagents ToolCallingAgent (LLM: Gemini free tier)
     -> tools: get_distance_km | compare_arq_protocols | estimate_transfer_time | crc_demo
Gradio also serves link_calculator and crc as an MCP server at /gradio_api/mcp/

## Run locally
    pip install -r requirements.txt
    echo LLM_API_KEY=your_key > .env
    python app.py
    pytest -q

## Screenshots of a full run

![Screenshot 1](images/1.png)

![Screenshot 2](images/2.png)

![Screenshot 3](images/3.png)

![Screenshot 4](images/4.png)





