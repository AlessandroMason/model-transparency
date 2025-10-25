#!/usr/bin/env python3
"""Detailed test script demonstrating model card signing with step-by-step explanations.

This script shows the complete flow with detailed output at each step:
1. Create a simple test model (just a text file)
2. Create a model card with metadata
3. Hash the model and show the manifest
4. Sign the model with the model card embedded
5. Inspect the signature structure
6. Verify and extract the model card
"""

import pathlib
import json
import subprocess
import base64
from model_signing import model_card, signing, verifying, hashing


def print_section(title: str):
    """Print a formatted section header."""
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)


def print_step(step_num: int, description: str):
    """Print a formatted step header."""
    print(f"\n[STEP {step_num}] {description}")
    print("-" * 70)


def demo_model_card_signing():
    """Demonstrate signing a model with a model card with detailed output."""
    
    print_section("MODEL CARD SIGNING DEMONSTRATION")
    print("This demo shows how model cards are cryptographically bound to models")
    
    # Use a persistent directory so we can inspect the files
    test_dir = pathlib.Path(__file__).parent / "demo_output"
    test_dir.mkdir(exist_ok=True)
    
    print(f"\n📁 Working directory: {test_dir}")
    print("   (All test artifacts will be saved here for inspection)")
    
    # 1. Create a simple "model" (just files for demo purposes)
    print_step(1, "CREATE DEMO MODEL")
    model_dir = test_dir / "demo_model"
    model_dir.mkdir(exist_ok=True)
    
    # Create some mock model files
    (model_dir / "weights.txt").write_text("mock model weights data")
    (model_dir / "config.json").write_text('{"layers": 3, "units": 128}')
    (model_dir / "metadata.txt").write_text("model v1.0")
    
    print("✓ Created demo model with files:")
    for f in sorted(model_dir.iterdir()):
        size = f.stat().st_size
        print(f"  • {f.name} ({size} bytes)")
    
    # 2. Create a model card with metadata
    print_step(2, "CREATE MODEL CARD")
    card = model_card.ModelCard(
        description="Demo ML model for testing model card signing",
        version="1.0.0",
        author="Test User",
        license="Apache-2.0",
        intended_use="Testing and demonstration only",
        limitations="This is not a real model, just for demo",
        training_data="No real training data",
        metrics={"accuracy": 0.99, "loss": 0.01},
        additional_info={
            "framework": "test",
            "created": "2025-01-15"
        }
    )
    
    print("✓ Created model card:")
    print(card)
    
    # Save model card to JSON for inspection
    card_json_path = test_dir / "model_card.json"
    with open(card_json_path, "w") as f:
        json.dump(card.to_dict(), f, indent=2)
    print(f"\n💾 Saved to: {card_json_path.name}")
    
    # 3. Hash the model to create a manifest
    print_step(3, "HASH MODEL (Create Manifest)")
    print("Computing cryptographic hashes of all model files...")
    
    manifest = hashing.Config().hash(model_dir)
    print(f"✓ Manifest created for model: '{manifest.model_name}'")
    print(f"  Total files hashed: {len(list(manifest.resource_descriptors()))}")
    print("\n  File hashes:")
    for desc in manifest.resource_descriptors():
        print(f"    • {desc.identifier}")
        print(f"      {desc.digest.algorithm}: {desc.digest.digest_hex[:32]}...")
    
    print("\n📝 What is a manifest?")
    print("   A manifest is a list of all files in the model with their")
    print("   cryptographic hashes. It's like a 'table of contents' that")
    print("   ensures model integrity.")
    
    # 4. Generate cryptographic keys for signing
    print_step(4, "GENERATE CRYPTOGRAPHIC KEYS")
    key_path = test_dir / "signing_key.priv"
    pub_key_path = test_dir / "signing_key.pub"
    
    print("Generating elliptic curve (EC) key pair...")
    
    # Generate EC private key
    subprocess.run(
        ["openssl", "ecparam", "-name", "prime256v1", "-genkey", "-noout", 
         "-out", str(key_path)],
        check=True,
        capture_output=True
    )
    
    # Extract public key
    subprocess.run(
        ["openssl", "ec", "-in", str(key_path), "-pubout", "-out", str(pub_key_path)],
        check=True,
        capture_output=True
    )
    
    print(f"✓ Generated EC key pair:")
    print(f"  • Private key: {key_path.name}")
    print(f"  • Public key:  {pub_key_path.name}")
    
    print("\n📝 About EC keys:")
    print("   Elliptic Curve (EC) cryptography provides strong security with")
    print("   smaller key sizes. We use the prime256v1 curve (also called P-256).")
    
    # 5. Sign the model WITH the model card
    print_step(5, "SIGN MODEL WITH MODEL CARD")
    sig_path = test_dir / "model.sig"
    
    print("Creating signing payload...")
    print("  ├─ Model manifest (file hashes)")
    print("  ├─ Model card (metadata)")
    print("  └─ Predicate structure (in-toto format)")
    
    signing.Config() \
        .use_elliptic_key_signer(private_key=key_path) \
        .set_model_card(card) \
        .sign(model_dir, sig_path)
    
    print(f"\n✓ Signature created: {sig_path.name}")
    sig_size = sig_path.stat().st_size
    print(f"  Size: {sig_size} bytes")
    
    print("\n📝 What's in the signature?")
    print("   The signature file contains:")
    print("   • The manifest (model file hashes)")
    print("   • The model card (embedded in the predicate)")
    print("   • Cryptographic signature over all of this")
    print("   • Format: Sigstore bundle (JSON)")
    
    # 6. Inspect the signature structure
    print_step(6, "INSPECT SIGNATURE STRUCTURE")
    
    try:
        with open(sig_path, 'r') as f:
            sig_data = json.load(f)
        
        print("Signature file structure:")
        print(f"  • Media Type: {sig_data.get('mediaType', 'N/A')}")
        
        if 'dsseEnvelope' in sig_data:
            envelope = sig_data['dsseEnvelope']
            print(f"  • DSSE Envelope:")
            print(f"    - Payload Type: {envelope.get('payloadType', 'N/A')}")
            print(f"    - Signatures: {len(envelope.get('signatures', []))} signature(s)")
            
            # Decode and show payload structure (not signature itself)
            if 'payload' in envelope:
                payload_b64 = envelope['payload']
                payload_json = json.loads(base64.b64decode(payload_b64))
                
                print(f"\n  • Payload Contents:")
                print(f"    - Type: {payload_json.get('_type', 'N/A')}")
                print(f"    - Predicate Type: {payload_json.get('predicateType', 'N/A')}")
                
                predicate = payload_json.get('predicate', {})
                print(f"    - Predicate fields:")
                for key in predicate.keys():
                    if key == 'resources':
                        print(f"      • {key}: {len(predicate[key])} file(s)")
                    elif key == 'model_card':
                        print(f"      • {key}: ✓ PRESENT (this is our model card!)")
                    else:
                        print(f"      • {key}: ✓")
                
                # Save the decoded payload for inspection
                payload_path = test_dir / "signature_payload.json"
                with open(payload_path, 'w') as f:
                    json.dump(payload_json, f, indent=2)
                print(f"\n  💾 Saved decoded payload to: {payload_path.name}")
    
    except Exception as e:
        print(f"  ⚠️  Could not parse signature (using old format): {e}")
    
    # 7. Verify the signature and extract model card
    print_step(7, "VERIFY SIGNATURE & EXTRACT MODEL CARD")
    print("Verifying signature with public key...")
    print("This checks:")
    print("  1. Signature is cryptographically valid")
    print("  2. Model files haven't been tampered with")
    print("  3. Model card is authentic")
    
    print("\n" + "-"*70)
    print("VERIFICATION OUTPUT:")
    print("-"*70)
    
    try:
        verifying.Config() \
            .use_elliptic_key_verifier(public_key=pub_key_path) \
            .verify(model_dir, sig_path)
        
        print("-"*70)
        print("\n✓ Verification SUCCEEDED!")
        print("  • Signature is valid")
        print("  • Model integrity confirmed")
        print("  • Model card was automatically extracted and displayed above")
    
    except Exception as e:
        print("-"*70)
        print(f"\n✗ Verification FAILED: {e}")
    
    # 8. Demonstrate loading model card from JSON file
    print_step(8, "ALTERNATIVE: LOAD MODEL CARD FROM JSON FILE")
    
    print("You can also load model cards from external JSON files...")
    card_from_file = model_card.ModelCard.from_json_file(card_json_path)
    
    print(f"✓ Loaded model card from {card_json_path.name}")
    print(f"  Description: {card_from_file.description[:50]}...")
    
    # Sign with it
    sig_path2 = test_dir / "model_from_json.sig"
    signing.Config() \
        .use_elliptic_key_signer(private_key=key_path) \
        .set_model_card(card_from_file) \
        .sign(model_dir, sig_path2)
    
    print(f"✓ Created second signature: {sig_path2.name}")
    
    # Summary
    print_section("DEMONSTRATION COMPLETE")
    
    print(f"\n📁 All artifacts saved to: {test_dir}/")
    print("\nGenerated files:")
    for f in sorted(test_dir.rglob("*")):
        if f.is_file():
            rel_path = f.relative_to(test_dir)
            size = f.stat().st_size
            print(f"  • {rel_path} ({size:,} bytes)")
    
    print("\n" + "="*70)
    print("KEY TAKEAWAYS:")
    print("="*70)
    print("1. ✓ Model cards are embedded in the signature's PREDICATE")
    print("2. ✓ Model card is cryptographically bound to the model")
    print("3. ✓ Verification automatically extracts and displays the model card")
    print("4. ✓ Creates an immutable audit trail of model documentation")
    print("5. ✓ Backward compatible - signatures without model cards still work")
    
    print("\n📖 For more information, see MODEL_CARD_EXAMPLE.md")
    print(f"\n🔍 Inspect the files in {test_dir}/ to see the internal structure!")


if __name__ == "__main__":
    demo_model_card_signing()
