from pydantic import BaseModel
from typing import List


class Point(BaseModel):
    id: str
    x: float
    y: float
    label: int


class Anomaly(BaseModel):
    id: str
    distance: float
    label: int


class VisualizationResponse(BaseModel):
    cluster_count: int
    pca: List[Point]
    tsne: List[Point]
    anomalies: List[Anomaly]
