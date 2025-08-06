from mediatr import Mediator
from app.features.graphics.models import VisualizationResponse
from app.features.graphics.visualization_service import (
    generate_2d_visualizations_from_chromadb,
)


class GenerateVisualizationCommand:
    def __init__(
        self,
        collection_name: str = "documents_collection",
        limit: int = 100,
        n_clusters: int = None,
        outlier_percentile: float = 95.0,
    ):
        self.collection_name = collection_name
        self.limit = limit
        self.n_clusters = n_clusters
        self.outlier_percentile = outlier_percentile


@Mediator.handler
class GenerateVisualizationCommandHandler:
    async def handle(
        self, request: GenerateVisualizationCommand
    ) -> VisualizationResponse:
        coords = generate_2d_visualizations_from_chromadb(
            collection_name=request.collection_name,
            limit=request.limit,
            n_clusters=request.n_clusters,
            outlier_percentile=request.outlier_percentile,
        )
        return VisualizationResponse(**coords)
