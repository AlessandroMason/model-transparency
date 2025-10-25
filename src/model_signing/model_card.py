# Copyright 2025 The Sigstore Authors
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#      http://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

"""Model Card support for model signing.

Model cards provide metadata about ML models including their purpose, performance,
limitations, and ethical considerations. By signing model cards alongside models,
we create a verifiable chain of trust for both the model weights and its metadata.

This enables:
- Regulatory compliance (e.g., EU AI Act requires model documentation)
- Transparency about model capabilities and limitations
- Traceability of training data and metrics
- Immutable audit trail of model documentation
"""

import dataclasses
import json
import pathlib
from typing import Any, Optional


@dataclasses.dataclass
class ModelCard:
    """A minimal model card containing essential model metadata.
    
    This is a simplified model card format. For full model card schemas,
    consider using Model Card Toolkit or HuggingFace model cards.
    
    Attributes:
        description: Brief description of what the model does.
        version: Model version string (e.g., "1.0.0").
        author: Person or organization that trained the model.
        license: License under which the model is distributed.
        intended_use: Description of intended use cases.
        limitations: Known limitations or failure modes.
        training_data: Description of training data used.
        metrics: Performance metrics as key-value pairs.
        additional_info: Any other metadata as key-value pairs.
    """
    
    description: Optional[str] = None
    version: Optional[str] = None
    author: Optional[str] = None
    license: Optional[str] = None
    intended_use: Optional[str] = None
    limitations: Optional[str] = None
    training_data: Optional[str] = None
    metrics: Optional[dict[str, Any]] = None
    additional_info: Optional[dict[str, Any]] = None
    
    def to_dict(self) -> dict[str, Any]:
        """Convert model card to a dictionary for inclusion in signature.
        
        Returns:
            Dictionary with non-None fields only.
        """
        result = {}
        for field in dataclasses.fields(self):
            value = getattr(self, field.name)
            if value is not None:
                result[field.name] = value
        return result
    
    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "ModelCard":
        """Create ModelCard from dictionary (e.g., from signature).
        
        Args:
            data: Dictionary containing model card fields.
            
        Returns:
            ModelCard instance.
        """
        # Only use fields that are defined in the dataclass
        valid_fields = {f.name for f in dataclasses.fields(cls)}
        filtered_data = {k: v for k, v in data.items() if k in valid_fields}
        return cls(**filtered_data)
    
    @classmethod
    def from_json_file(cls, path: pathlib.Path) -> "ModelCard":
        """Load model card from a JSON file.
        
        Args:
            path: Path to JSON file containing model card.
            
        Returns:
            ModelCard instance.
        """
        with open(path, "r") as f:
            data = json.load(f)
        return cls.from_dict(data)
    
    def __str__(self) -> str:
        """Pretty-print model card for display."""
        lines = ["Model Card:"]
        for field in dataclasses.fields(self):
            value = getattr(self, field.name)
            if value is not None:
                # Format field name nicely
                name = field.name.replace("_", " ").title()
                if isinstance(value, dict):
                    lines.append(f"  {name}:")
                    for k, v in value.items():
                        lines.append(f"    {k}: {v}")
                else:
                    lines.append(f"  {name}: {value}")
        return "\n".join(lines)

