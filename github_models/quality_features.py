"""Auditable training-only components for unvalidated Quality Score v0."""
from datetime import timedelta
from github_models.quality_audit import stamp, finite, experimental_score


def components(target, training_rows, feature_evidence):
    blocked=lambda reason:dict(score=None,status=reason,top_eligible=False)
    try:
        freeze=stamp(target['frozen_at_utc']);p=target['probability']
        if not finite(p) or not 0<=p<=1:return blocked('invalid_probability')
        peers=target['model_probabilities']
        if len(peers)<2 or any(not finite(v) or not 0<=v<=1 for v in peers.values()):
            return blocked('agreement_unavailable')
        if not feature_evidence or any(not isinstance(x.get('available'),bool) for x in feature_evidence.values()):
            return blocked('feature_evidence_missing')
        available=0;observations=[]
        for v in feature_evidence.values():
            if v['available']:
                at=stamp(v['available_at_utc'])
                if at>=freeze:return blocked('feature_leakage')
                available+=1;observations.append(at)
        rows=[r for r in training_rows if r['variant']==target['variant'] and r['market']==target['market']]
        if not rows:return blocked('training_evidence_missing')
        ids={};unique=set();source_ids={}
        for r in rows:
            if r['fixture_id']==target['fixture_id'] or (r.get('source_fixture_id') and r.get('source_fixture_id')==target.get('source_fixture_id')):
                return blocked('target_in_training')
            if r['status']!='settled' or type(r['hit']) is not bool or not finite(r['probability']) or not 0<=r['probability']<=1:
                return blocked('invalid_training_record')
            source=r.get('source_fixture_id')
            if not isinstance(source,str) or not source:return blocked('missing_training_source')
            if source:
                if source in source_ids and source_ids[source]!=r['fixture_id']:return blocked('aliased_training_fixture')
                source_ids[source]=r['fixture_id']
            published=stamp(r['result_published_at_utc'])
            if published+timedelta(hours=48)>freeze:return blocked('training_label_embargo')
            if not stamp(r['frozen_at_utc'])<stamp(r['kickoff_utc'])<stamp(r['result_completed_at_utc'])<=published:
                return blocked('training_chronology')
            observations.append(published)
            ident=(r['fixture_id'],r['selection'],r['line'])
            if ident in unique:return blocked('duplicate_training_selection')
            unique.add(ident);ids[r['fixture_id']]=stamp(r['kickoff_utc']).date()
        # Whole dates, never random rows: three nonoverlapping chronological windows.
        days=sorted(set(ids.values()));a=len(days)//3;b=2*len(days)//3
        windows=[]
        for days_in_window in (days[:a],days[a:b],days[b:]):
            group=[r for r in rows if ids[r['fixture_id']] in days_in_window]
            if len({r['fixture_id'] for r in group})<20:return blocked('stability_sample_below_20')
            windows.append(sum((r['probability']-int(r['hit']))**2 for r in group)/len(group))
        result=experimental_score(probability=p,historical_brier=sum((r['probability']-int(r['hit']))**2 for r in rows)/len(rows),
              independent_fixtures=len(ids),completeness=available/len(feature_evidence),agreement=1-max(peers.values())+min(peers.values()),
              stability=1-max(windows)+min(windows),evidence_before=max(observations).isoformat(),forecast_at=freeze.isoformat())
        result.update(training_fixtures=len(ids),window_brier=windows,required_features=sorted(feature_evidence),formula_version='quality-v0-unvalidated')
        return result
    except (ValueError,TypeError,KeyError,AttributeError):return blocked('incomplete_component_evidence')
