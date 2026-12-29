"""Recommendations package exports."""

from recommendations.dependency_recommendations import generate_dependency_recommendations
from recommendations.recommendation_engine import build_recommendations
from recommendations.risk_recommendations import generate_risk_recommendations
from recommendations.testing_recommendations import generate_testing_recommendations

__all__ = [
    "build_recommendations",
    "generate_dependency_recommendations",
    "generate_risk_recommendations",
    "generate_testing_recommendations",
]
