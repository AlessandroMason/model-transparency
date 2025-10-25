# Model Card Signing Example

This document demonstrates how to sign models with model card metadata, creating an immutable record of both the model weights and its documentation.

## Why Sign Model Cards?

Model cards provide transparency about:
- **Purpose**: What the model does and intended use cases
- **Performance**: Metrics showing model capabilities
- **Limitations**: Known failure modes and constraints
- **Training**: Information about training data and process
- **Ethics**: Bias considerations and responsible AI practices

By signing model cards with models, you:
- Create **verifiable documentation** (can't be altered after signing)
- Enable **regulatory compliance** (EU AI Act, etc.)
- Provide **transparency** to model users
- Build **trust** through immutable audit trails

## Quick Start

### 1. Create a Model Card JSON File

Create `my_model_card.json`:

```json
{
  "description": "BERT model fine-tuned on financial sentiment analysis",
  "version": "1.0.0",
  "author": "ML Team",
  "license": "Apache-2.0",
  "intended_use": "Sentiment analysis for financial news articles",
  "limitations": "May not perform well on non-English text or informal language",
  "training_data": "FinBERT dataset with 10,000 labeled articles",
  "metrics": {
    "accuracy": 0.94,
    "f1_score": 0.93
  }
}
```

### 2. Sign Your Model with Model Card (CLI)

```bash
# Using Sigstore (default)
model_signing sign my_model/ --model-card my_model_card.json

# Using private key
model_signing sign key my_model/ \
  --private_key key.priv \
  --model-card my_model_card.json

# Using certificate
model_signing sign certificate my_model/ \
  --private_key key.priv \
  --signing_certificate cert.pem \
  --model-card my_model_card.json
```

### 3. Verify and See Model Card

```bash
# Verification automatically extracts and displays the model card
model_signing verify my_model/ \
  --signature model.sig \
  --identity "user@example.com" \
  --identity_provider "https://accounts.google.com"
```

Output will show:
```
============================================================
Model Card:
  Description: BERT model fine-tuned on financial sentiment analysis
  Version: 1.0.0
  Author: ML Team
  License: Apache-2.0
  Intended Use: Sentiment analysis for financial news articles
  Limitations: May not perform well on non-English text or informal language
  Training Data: FinBERT dataset with 10,000 labeled articles
  Metrics:
    accuracy: 0.94
    f1_score: 0.93
============================================================

Verification succeeded
```

## API Usage

### Signing with Model Card

```python
import model_signing

# Create model card
card = model_signing.model_card.ModelCard(
    description="BERT for financial sentiment",
    version="1.0.0",
    author="ML Team",
    license="Apache-2.0",
    intended_use="Financial news sentiment analysis",
    limitations="English only, may not work on informal text",
    training_data="FinBERT dataset (10k articles)",
    metrics={"accuracy": 0.94, "f1": 0.93},
)

# Sign with model card
model_signing.signing.Config() \
    .use_sigstore_signer() \
    .set_model_card(card) \
    .sign("my_model/", "model.sig")
```

### Loading Model Card from File

```python
import model_signing

# Load from JSON
card = model_signing.model_card.ModelCard.from_json_file("my_model_card.json")

# Sign with loaded card
model_signing.signing.Config() \
    .use_elliptic_key_signer(private_key="key.priv") \
    .set_model_card(card) \
    .sign("my_model/", "model.sig")
```

### Verification Automatically Shows Model Card

```python
import model_signing

# Model card is automatically extracted and displayed during verification
model_signing.verifying.Config() \
    .use_sigstore_verifier(
        identity="user@example.com",
        oidc_issuer="https://accounts.google.com"
    ) \
    .verify("my_model/", "model.sig")
```

## Model Card Fields

All fields are optional. Include what's relevant for your use case:

| Field | Type | Description |
|-------|------|-------------|
| `description` | string | Brief description of the model |
| `version` | string | Model version (e.g., "1.0.0") |
| `author` | string | Person or org that trained the model |
| `license` | string | License (e.g., "Apache-2.0", "MIT") |
| `intended_use` | string | Intended use cases and applications |
| `limitations` | string | Known limitations and failure modes |
| `training_data` | string | Description of training data |
| `metrics` | dict | Performance metrics (any key-value pairs) |
| `additional_info` | dict | Any other metadata |

## Real-World Example

```json
{
  "description": "ResNet-50 trained on chest X-rays for pneumonia detection",
  "version": "2.1.0",
  "author": "Hospital ML Research Team",
  "license": "MIT",
  "intended_use": "Assist radiologists in preliminary pneumonia screening. NOT for standalone diagnosis. Must be reviewed by qualified medical professional.",
  "limitations": "Trained only on adult patients. Performance may degrade on pediatric cases. Not validated for COVID-19 pneumonia. May have reduced accuracy on non-standard X-ray equipment.",
  "training_data": "ChestX-ray14 dataset: 112,120 frontal-view X-rays from 30,805 patients. Images from 2002-2017. Balanced 50-50 pneumonia/normal cases.",
  "metrics": {
    "accuracy": 0.88,
    "sensitivity": 0.91,
    "specificity": 0.85,
    "auc_roc": 0.94,
    "validation_set_size": 5000
  },
  "additional_info": {
    "framework": "TensorFlow 2.12",
    "training_time": "72 hours on 8x V100 GPUs",
    "ethical_review": "Approved by IRB protocol #2024-001",
    "bias_analysis": "Performance slightly lower on patients >70 years old",
    "last_updated": "2025-01-15",
    "contact": "ml-team@hospital.org"
  }
}
```

## Benefits

✅ **Immutable Documentation**: Model card is cryptographically signed with the model  
✅ **Regulatory Compliance**: Satisfies EU AI Act documentation requirements  
✅ **Transparency**: Users can verify model metadata hasn't been altered  
✅ **Trust**: Build confidence through verifiable claims  
✅ **Audit Trail**: Every signing event recorded in transparency log (with Sigstore)  
✅ **Backward Compatible**: Signatures without model cards still verify normally  

## Integration with Standards

This implementation is compatible with:
- **Model Card Toolkit** (Google): Can export to this format
- **HuggingFace Model Cards**: Can convert from README.md format
- **EU AI Act**: Provides required documentation fields
- **ISO/IEC standards**: Aligns with AI system documentation requirements

## Next Steps

- See `example_model_card.json` for a complete example
- Integrate with your ML pipeline to automatically generate model cards
- Consider using Model Card Toolkit for richer model cards
- Add model card validation in your CI/CD pipeline

