from __future__ import annotations

PROBES = ("d_s", "d_V", "d_B", "d_w")
SPACE_PROBES = PROBES[:3]
EXPONENTS = ("d_s", "d_V", "d_w")
TWINS = ("empty", "given")
LATTICES = ("square", "triangular", "cubic", "bcc", "fcc", "tesseract")
SIGNS = ("neg", "zero", "pos")
SHARES = ("locality", "swap")
DIGEST = ("termination", "final_edges", "peak_edges", "max_degree", "moves", "accepted_moves", "work_units")
PROBED = ("local_d_s", "half_volume_radius", "giant_fraction")
ARCHIVE_ENDINGS = (".tar.zst", "_tar.zst")
