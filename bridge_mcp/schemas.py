from typing import List, Dict, Optional
from pydantic import BaseModel

class BridgeStep(BaseModel):
    name: str
    description: str
    level: int = 0
    action: Optional[str] = None
    metaphor: Optional[str] = None

class BridgeCrossResult(BaseModel):
    intent: str
    steps: List[BridgeStep]
    insights: Dict
    consult_output: Dict
