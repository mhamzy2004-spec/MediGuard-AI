"""Sequential persistent workers; reuse frozen I03 evidence and ranking."""
from pathlib import Path
import sys, multiprocessing as mp, tempfile, time, json, argparse
from functools import lru_cache
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT/'scripts/experiments'))
sys.path.insert(0, str(ROOT/'scripts'))

def worker(kind, conn):
    try:
        import stage_12d_live_i03 as live
        if kind == 'visual':
            import stage_12b_live_visual as v
            # Cache unchanged loaders, including feature banks and metadata.
            v.cnn.load_model = lru_cache(None)(v.cnn.load_model)
            v.cnn.build_transform = lru_cache(None)(v.cnn.build_transform)
            v.dino.load_dinov2 = lru_cache(None)(v.dino.load_dinov2)
            import numpy as np
            import pandas as pd
            load, read = np.load, pd.read_csv
            cached_load, cached_read = lru_cache(None)(load), lru_cache(None)(read)
            def bank_load(path, *args, **kwargs):
                if isinstance(path, Path) and path.name == 'reference_features.npy':
                    return cached_load(path, *args, **kwargs)
                return load(path, *args, **kwargs)
            def bank_read(path, *args, **kwargs):
                if isinstance(path, Path) and path.name == 'reference_metadata.csv':
                    return cached_read(path, *args, **kwargs)
                return read(path, *args, **kwargs)
            np.load, pd.read_csv = bank_load, bank_read
        conn.send(('ok', None))
        while True:
            request = conn.recv()
            if request is None: break
            try:
                image, output = request
                live.worker(kind, Path(image), Path(output))
                conn.send(('ok', None))
            except Exception:
                import traceback
                conn.send(('error', traceback.format_exc()))
    except Exception:
        import traceback
        conn.send(('error', traceback.format_exc()))
    finally:
        conn.close()

class RecognitionService:
    def __init__(self):
        self.workers = {}
        self.ctx = mp.get_context('spawn')
    def _receive(self, conn):
        if not conn.poll(300): raise TimeoutError('Worker timed out')
        status, data = conn.recv()
        if status != 'ok': raise RuntimeError(data)
    def _run(self, kind, image, output):
        if kind not in self.workers:
            parent, child = self.ctx.Pipe()
            p = self.ctx.Process(target=worker, args=(kind, child))
            p.start(); child.close()
            self.workers[kind] = (p, parent)
            self._receive(parent)
        p, conn = self.workers[kind]
        conn.send((str(image), str(output)))
        self._receive(conn)
    def recognize(self, image):
        import pandas as pd
        from stage_12d_live_i03 import rank_i03
        image = Path(image).resolve(strict=True)
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            for kind, filename in [('visual','visual.csv'),('paddleocr','paddle.json'),('easyocr','easy.json')]:
                self._run(kind, image, folder/filename)
            h = pd.read_csv(folder/'visual.csv')
            o = json.loads((folder/'paddle.json').read_text(encoding='utf-8'))
            o.update(json.loads((folder/'easy.json').read_text(encoding='utf-8')))
            result = rank_i03(h, {k:v['text'] for k,v in o.items()})
            result.update(ocr=o, image_path=str(image))
            return result
    def close(self):
        for p, conn in self.workers.values():
            try: conn.send(None)
            except (OSError, EOFError): pass
            p.join(5)
            if p.is_alive(): p.terminate(); p.join()
            conn.close()
        self.workers.clear()
    def __enter__(self): return self
    def __exit__(self, *args): self.close()

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--image', required=True, type=Path)
    parser.add_argument('--repeat', type=int, default=3)
    args = parser.parse_args()
    if args.repeat < 2: parser.error('Use at least two scans')
    records = []
    with RecognitionService() as service:
        for i in range(args.repeat):
            start = time.perf_counter()
            result = service.recognize(args.image)
            row = dict(scan=i+1, seconds=round(time.perf_counter()-start,3), **result)
            records.append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
    parity = all(r['top5_ids']==records[0]['top5_ids'] and r['prediction']==records[0]['prediction'] for r in records)
    summary = {'cold_seconds':records[0]['seconds'], 'warm_mean_seconds':sum(r['seconds'] for r in records[1:])/(len(records)-1), 'repeat_parity':parity, 'accepted':0,'verified':0}
    out = ROOT/'results/experiments/stage_15_speed_pilot'
    out.mkdir(parents=True,exist_ok=True)
    (out/'benchmark.json').write_text(json.dumps({'summary':summary,'scans':records},indent=2,ensure_ascii=False),encoding='utf-8')
    print(json.dumps(summary,indent=2)); print('Saved:',out)

if __name__ == '__main__':
    mp.freeze_support()
    main()
