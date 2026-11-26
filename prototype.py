"""Reproducible synthetic retail demonstration. Python 3.10+, standard library only."""
import csv, json, math, random, statistics, argparse
from pathlib import Path
from datetime import date, timedelta

SEED = 261127
STORES = 40
SKUS = 10
DAYS = 210
HOLDOUT = 28

def generate():
    rng = random.Random(SEED)
    rows = []
    for s in range(1, STORES + 1):
        for k in range(1, SKUS + 1):
            on_hand = 30
            pipeline = {}
            for t in range(DAYS):
                dt = date(2026, 1, 1) + timedelta(days=t)
                promo = int((t // 14 + k) % 7 == 0)
                base = (5 + k % 6) * (0.8 + s % 9 / 20)
                weekly = [0.85, 0.90, 0.95, 1.0, 1.15, 1.4, 1.2][dt.weekday()]
                demand = max(0, round(base * weekly * (1 + 0.5 * promo) + rng.gauss(0, 1.7)))
                on_hand += pipeline.pop(t, 0)
                opening = on_hand
                sales = min(demand, on_hand)
                on_hand -= sales
                # Deliberately basic synthetic incumbent. Fixed target, two day lead time.
                position = on_hand + sum(pipeline.values())
                order = max(0, math.ceil((base * 3 - position) / 6) * 6)
                if order:
                    pipeline[t + 2] = pipeline.get(t + 2, 0) + order
                rows.append(dict(store=f'S{s:02}', sku=f'K{k:02}', category='Grocery' if k <= 6 else 'Apparel',
                    day=t, date=dt.isoformat(), weekday=dt.weekday(), promo=promo,
                    opening=opening, sales=sales, latent_demand=demand,
                    stockout=int(sales < demand), closing=on_hand, order=order))
    return rows

def predict(history, target, method='candidate'):
    """Past-only daily forecast. Candidate learns weekday level from in-stock rows."""
    past = [r for r in history if r['day'] < target['day']]
    if not past:
        return 0.0, 'manual_review_no_history'
    seasonal = [r for r in past if r['weekday'] == target['weekday']]
    if method == 'naive':
        return float(seasonal[-1]['sales'] if seasonal else past[-1]['sales']), 'seasonal_naive'
    usable = [r for r in seasonal if not r['stockout']][-4:]
    if len(usable) < 2:
        usable = [r for r in past if not r['stockout']][-14:]
    if not usable:
        return float(statistics.mean(r['sales'] for r in past[-7:])), 'manual_review_censored'
    level = statistics.mean(r['sales'] / (1 + 0.5 * r['promo']) for r in usable)
    return max(0.0, level * (1 + 0.5 * target['promo'])), 'candidate'

def recommend(daily, on_hand, on_order=0, lead=2, review=1, safety_days=1, pack=6, cap=120):
    if min(daily, on_hand, on_order, lead, review, safety_days, cap) < 0 or pack <= 0:
        raise ValueError('Invalid inventory parameter')
    need = max(0, daily * (lead + review + safety_days) - on_hand - on_order)
    return min(math.floor(cap / pack) * pack, math.ceil(need / pack) * pack)

def validate(rows):
    keys = set()
    for r in rows:
        key = r['store'], r['sku'], r['day']
        if key in keys:
            raise ValueError('Duplicate store SKU day')
        keys.add(key)
        if min(r['sales'], r['opening'], r['closing']) < 0 or r['sales'] > r['opening']:
            raise ValueError('Invalid inventory balance')
        if r['opening'] - r['sales'] != r['closing']:
            raise ValueError('Inventory does not reconcile')

def analyse(rows):
    validate(rows)
    groups = {}
    for r in rows:
        groups.setdefault((r['store'], r['sku']), []).append(r)
    detail, recs = [], []
    cut = DAYS - HOLDOUT
    for key, series in sorted(groups.items()):
        # Rolling one-day holdout evaluation. Yesterday becomes available, future never does.
        for target in series[cut:]:
            history = series[:target['day']]
            n, _ = predict(history, target, 'naive')
            p, status = predict(history, target)
            detail.append(dict(store=key[0], sku=key[1], day=target['day'], actual=target['latent_demand'], naive=n, candidate=p, status=status))
        last = series[-1]
        target = dict(last, day=DAYS, weekday=(last['weekday'] + 1) % 7, promo=0)
        p, status = predict(series, target)
        recs.append(dict(store=key[0], sku=key[1], forecast=round(p, 4), on_hand=last['closing'],
            assumed_on_order=0, proposed_units=recommend(p, last['closing']), status=status,
            action='Planner approval required; reconcile live open orders first'))
    den = sum(r['actual'] for r in detail)
    metrics = {}
    for method in ['naive', 'candidate']:
        metrics[method + '_wape'] = sum(abs(r[method]-r['actual']) for r in detail) / den
        metrics[method + '_bias'] = sum(r[method]-r['actual'] for r in detail) / den
    window = [r for r in rows if r['day'] >= cut]
    metrics.update(rows=len(rows), stores=STORES, skus=SKUS, days=DAYS, holdout_rows=len(detail),
        baseline_stockout_days=sum(r['stockout'] for r in window), baseline_eligible_days=len(window),
        baseline_stockout_rate=sum(r['stockout'] for r in window)/len(window),
        holdout_actual_units=den, baseline_lost_units=sum(r['latent_demand']-r['sales'] for r in window))
    return detail, recs, metrics

def write_csv(path, rows):
    with path.open('w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def run(out):
    out.mkdir(parents=True, exist_ok=True)
    rows=generate(); detail,recs,metrics=analyse(rows)
    write_csv(out/'synthetic_daily.csv', rows)
    write_csv(out/'holdout_predictions.csv', detail)
    write_csv(out/'recommendations.csv', recs)
    (out/'metrics.json').write_text(json.dumps(metrics, indent=2)+'\n')
    print(json.dumps(metrics, indent=2))
    return metrics

if __name__ == '__main__':
    ap=argparse.ArgumentParser(); ap.add_argument('--output',type=Path,default=Path('results'))
    run(ap.parse_args().output)
