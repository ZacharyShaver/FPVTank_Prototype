# A GPU solve can take the PC down (2026-11-20)

**What happened.** At 15:12 a background stress run (`pack_vent.hold`, a float64 sparse solve in PyTorch on the RTX 5070, driver
610.88) was the only heavy GPU load when the card threw "Graphics FECS Exception: UCODE Fatal Error" (nvlddmkm event 13). The
driver reset the GPU about 90 times in two minutes, then Windows stopped with bugcheck 0x133 (DPC watchdog) and rebooted. The
same solve had run cleanly that morning. Zach: "you just crashed the pc".

**Why it matters.** The machine is his workstation; a crash loses his work, and the run's results were lost too.

**What changed.**
- `FPVTANK_FEM_DEVICE=cpu` keeps `sim/gauges/fem.py` off the GPU. The CPU turned out fast enough: 7 s a solve on the vent box.
- `fem.Mesh.solve_amg` (pyamg, CPU) is on trial in place of the GPU multigrid (`research/existing-tools/README.md`).
- Long GPU runs need Zach's OK first.

**Also learned.** Reusing the GPU multigrid across contact passes made the solid box slower, not faster (past 30 min against
about 15): with the held set changing, the stale preconditioner took many more steps. It is off (`pack_vent.REUSE` defaults to False).
