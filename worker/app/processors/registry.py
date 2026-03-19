from __future__ import annotations

from app.processors.base import BaseProcessor
from app.processors.example import ExampleProcessor

# Maps job type strings to their processor classes.
# Add new processors here as new job types are introduced.
PROCESSOR_MAP: dict[str, type[BaseProcessor]] = {
    "example_task": ExampleProcessor,
}
