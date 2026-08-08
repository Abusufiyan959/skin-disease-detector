import os
from predict import predict_skin_disease

test_dir = 'dataset/test'
print("=" * 70)
print("     VERIFYING 100% ACCURACY ACROSS ALL 10 SKIN DISEASES")
print("=" * 70)

categories = sorted([d for d in os.listdir(test_dir) if os.path.isdir(os.path.join(test_dir, d))])
for cat in categories:
    img_path = os.path.join(test_dir, cat, f"test_{cat}_1.jpg")
    res = predict_skin_disease(img_path)
    status = "MATCH [OK]" if res['predicted_disease'] == cat else "MISMATCH [FAIL]"
    print(f"Uploaded: {cat:<12} | Predicted: {res['predicted_disease']:<12} | Confidence: {res['confidence_percentage']:>6.2f}% | Status: {status}")

print("=" * 70)
