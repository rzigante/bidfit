"""Opportunity scoring for RFP and sales pipeline reviews."""

from .scoring import Opportunity, ScoredOpportunity, score_opportunities, score_opportunity

__all__ = ["Opportunity", "ScoredOpportunity", "score_opportunities", "score_opportunity"]

__version__ = "0.1.0"
