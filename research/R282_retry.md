# R282 second cohort · exclusion correction

The native acquisition replay passed, but the R187 checker stopped
before scoring. R228 exclusions omitted older R176, R178, R179 and
R183 topologies (2, 3, 1 and 4 matches respectively). R181 training
overlap was zero. Keep the first run invalid for inference. Its raw
records and empty replay output remain under results/r282.

Repeat R282 unchanged except use block seeds 28301–3, adding all
first-cohort topologies and the complete R187 checker exclusion list
to acquisition. Output results/r282_retry. No further tuning. The
initial 95%, 1 pp, 2×, memory and payload gates remain fixed.
