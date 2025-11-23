"""
🧠 AI CV ATS CHECKER PRO v3.1 — Llama 3.1 + Advanced Metrics
WRAPPER to use the WORKING notebook implementation
"""

import logging
from .ats_notebook_service import analyze_ats_pro

logger = logging.getLogger(__name__)


def create_advanced_ats_analyzer():
    """
    Factory function to create analyzer
    Now returns a simple wrapper that uses the notebook code
    """
    return NotebookATSAnalyzer()


class NotebookATSAnalyzer:
    """
    Wrapper class that delegates to the working notebook implementation
    """
    
    def analyze_ats_comprehensive(self, resume_text: str, file_path: str = None) -> dict:
        """
        Main analysis entry point
        Delegates to the notebook's analyze_ats_pro function which WORKS
        """
        logger.warning("📊 Starting comprehensive ATS analysis using NOTEBOOK implementation")
        logger.warning(f"📝 Text length: {len(resume_text)} characters")
        
        try:
            # Use the EXACT notebook code that works
            result = analyze_ats_pro(resume_text)
            
            logger.warning(f"✅ Notebook analysis completed, score: {result.get('overall_score', 'N/A')}")
            
            return result
            
        except Exception as e:
            logger.error(f"❌ Notebook analysis failed: {e}", exc_info=True)
            # Return minimal fallback
            return {
                "overall_score": 0,
                "metrics": {},
                "detailed_report": f"Analysis failed: {str(e)}"
            }
