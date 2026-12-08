# -*- coding: utf-8 -*-
"""
ULTRON Modules Package
Erweiterbare Module fuer zusaetzliche Funktionalitaet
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
