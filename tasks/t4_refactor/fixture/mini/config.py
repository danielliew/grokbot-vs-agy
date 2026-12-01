from dataclasses import dataclass


@dataclass(frozen=True)
class CodecConfig:
    fps: int = 50
    sample_rate: int = 48000
    n_codebooks: int = 4
