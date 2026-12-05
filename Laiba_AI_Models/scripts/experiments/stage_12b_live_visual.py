"""Live visual evidence, using unchanged Stage 09C1/C2 extractors."""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
import stage_09c1_visual_model_comparison as cnn
import stage_09c2_dinov2_evaluation as dino

ROOT = Path(__file__).resolve().parents[2]
BANK = ROOT / 'datasets/features/final'
MODELS = {'resnet50':2048, 'efficientnet_b0':1280, 'efficientnet_b3':1536, 'dinov2':384}

def visual_scores(image_path, audit=False):
    image_path = Path(image_path).resolve(strict=True)
    records = []
    for name, dim in MODELS.items():
        folder = BANK / name
        matrix = np.load(folder / 'reference_features.npy', allow_pickle=False)
        meta = pd.read_csv(folder / 'reference_metadata.csv')
        if matrix.shape != (168, dim) or len(meta) != 168 or not np.isfinite(matrix).all() or meta.drug_id.nunique() != 168 or not np.array_equal(meta.feature_index.to_numpy(), np.arange(168)):
            raise ValueError(f'Invalid bank: {name}')
        if name == 'dinov2':
            processor, model = dino.load_dinov2()
            vector, elapsed = dino.extract_feature(image_path, processor, model)
        else:
            model, weights = cnn.load_model(name)
            transform, size = cnn.build_transform(name)
            vector, elapsed = cnn.extract_feature(image_path, model, transform, size, dim)
        scores = np.clip(matrix @ vector, -1, 1)
        ranking = np.argsort(-scores, kind='stable')
        if audit:
            matches = [i for i, p in enumerate(meta.image_path) if (ROOT / p).resolve() == image_path]
            if len(matches) != 1:
                raise ValueError('Audit requires an original reference image')
            i = matches[0]
            if not np.allclose(vector, matrix[i], atol=1e-4, rtol=1e-4):
                raise ValueError(f'{name}: live feature differs from saved row')
            print(f'{name}: live feature parity PASS; cosine={scores[i]:.8f}')
        for rank, i in enumerate(ranking, 1):
            records.append({'model': dino.MODEL_KEY if name == 'dinov2' else name, 'candidate_id':str(meta.iloc[i].drug_id), 'rank':rank, 'similarity':float(scores[i]), 'image_path':str(image_path)})
        print(f'{name}: top candidate {meta.iloc[ranking[0]].drug_id}; {elapsed:.3f}s')
        del model
    return pd.DataFrame(records)

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--image', type=Path)
    parser.add_argument('--audit-reference', action='store_true')
    args = parser.parse_args()
    if args.audit_reference and args.image is None:
        meta = pd.read_csv(BANK / 'resnet50/reference_metadata.csv')
        args.image = ROOT / meta.iloc[0].image_path
    if args.image is None:
        parser.error('Supply --image or --audit-reference')
    scores = visual_scores(args.image, audit=args.audit_reference)
    out = ROOT / 'results/experiments/stage_12b_live_visual'
    out.mkdir(parents=True, exist_ok=True)
    scores.to_csv(out / 'all_candidate_scores.csv', index=False)
    print(f'{len(scores)} candidate scores; all UNVERIFIED. Saved to {out}')

if __name__ == '__main__':
    main()
