"""
ULTRON Modules Package
Erweiterbare Module für zusätzliche Funktionalität
"""

from .osint import OSINTModule, CompanyResearch
from .automation import SystemAutomation, AppAutomation, TextAutomation

__all__ = [
    # OSINT
    "OSINTModule",
    "CompanyResearch",
    # Automation
    "SystemAutomation",
    "AppAutomation", 
    "TextAutomation",
]
