import logging
from fastapi import APIRouter, HTTPException, status, Query
from mediatr import Mediator
from app.features.graphics.models import VisualizationResponse
from app.features.graphics.commands.generate_visualization_command import (
    GenerateVisualizationCommand,
)
from app.crosscutting.logger import get_logger

logger = get_logger(__name__)


class GraphicsController:
    def __init__(self, mediator: Mediator):
        self.mediator = mediator
        self.router = APIRouter(tags=["Graphic"])
        self._add_routes()

    def _add_routes(self):
        @self.router.get(
            "/",
            response_model=VisualizationResponse,
            description="Fetch 2D PCA & t-SNE coords from ChromaDB embeddings, including clustering and anomalies",
        )
        async def generate_visualizations(
            collection_name: str = Query("documents_collection"),
            limit: int = Query(100, gt=0, le=1000),
            n_clusters: int = Query(
                None, gt=0, le=100, description="Number of clusters (optional)"
            ),
            outlier_percentile: float = Query(
                95.0, ge=80.0, le=100.0, description="Outlier threshold percentile"
            ),
        ) -> VisualizationResponse:
            try:
                cmd = GenerateVisualizationCommand(
                    collection_name=collection_name,
                    limit=limit,
                    n_clusters=n_clusters,
                    outlier_percentile=outlier_percentile,
                )
                return await self.mediator.send_async(cmd)
            except Exception as e:
                logger.error("Visualization error: %s", e)
                raise HTTPException(
                    status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                    detail=str(e),
                )
