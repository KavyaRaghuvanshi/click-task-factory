FROM python:3.11-slim

RUN apt-get update && apt-get install -y git && rm -rf /var/lib/apt/lists/*

RUN git clone https://github.com/pallets/click.git /workspace/click
WORKDIR /workspace/click
RUN git checkout 934813e4d421071a1b3db3973c02fe2721359a6e

RUN pip install --no-cache-dir -e . "pytest>=8.0,<9.0"

WORKDIR /workspace/click
