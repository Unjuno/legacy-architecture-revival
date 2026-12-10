#!/bin/sh
set -eu
cd "$(dirname "$0")/../.."
python scripts/mechanics_controlled_property_streaming.py
