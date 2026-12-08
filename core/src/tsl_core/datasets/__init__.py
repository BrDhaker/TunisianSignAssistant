"""Dataset adapters: every dataset-specific detail (videos, crop, annotation columns) lives in its module here."""

from tsl_core.datasets import djo_lst, ministere_lst
from tsl_core.datasets.source import Segment, SourceSet

DATASETS: dict[str, SourceSet] = {djo_lst.SOURCE.name: djo_lst.SOURCE, ministere_lst.SOURCE.name: ministere_lst.SOURCE}

__all__ = ["DATASETS", "Segment", "SourceSet"]
