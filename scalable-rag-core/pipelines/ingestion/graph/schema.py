# We also have to extract a Knowledge Graph.To keep our graph clean we must define a strict schema. Without this,the LLM will hallucinate random relation ship types

from typing import Literal

# Restrict the LLM to only these entitties/relationships
VALID_NODE_LABELS = Literal["Person", "Organization", "Location", "Concept", "Product"]

VALID_RELATION_TYPES = Literal["WORKS_FOR", "LOCATED_IN", "RELATES_TO", "PART_OF"]

class GraphSchema:
    @staticmethod
    def get_system_prompt() -> str:
        return f"Extract nodes/edges. Allowed Labels: {VALID_NODE_LABELS.__args__}..."