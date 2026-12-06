# R67 execution amendment 006 — route-isolated RSS imports

Date: 2026-12-06. The first 18 isolated RSS measurements were produced, but inspection found the shared profiler imported PyTorch unconditionally. That makes the student route's process include a large teacher-only dependency, invalidating the registered teacher-versus-compiled-table runtime memory comparison. Preserve those raw measurements and audit under `confirmation/memory_attempt_001/`; do not use them for adjudication.

Change the profiler to import PyTorch and the neural model only for the teacher route. The table runtime and JSON traversal use only the Python standard library. Rerun all 18 route/program/seed workers with this single corrected source so measurements remain comparable. This is a measurement correction; it changes no data, model, rule table, accuracy, speed measurement, or gate. Commit the correction and attempt archive before rerunning.
