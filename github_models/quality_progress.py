"""Receipt progress, never a post-hoc holdout performance or calibration gate."""
from copy import deepcopy
from collections import Counter
from github_models.quality_audit import stamp
from github_models.quality_holdout import BASELINE_SHA, START, merge_receipts


def progress(observations, *, as_of):
    """Use GitHub artifact creation as an independent upper bound on receipt time.

    Callers must verify the main collector and successful source run/attempt before
    supplying observations. A failed subsequent audit is not a failed receipt.
    No outcomes, frozen probabilities or historical receipt times are rewritten.
    """
    accepted=[];late=0;rejections=Counter();artifacts=[]
    for observation in observations:
        r=deepcopy(observation['receipt']);proof=observation['proof']
        if (proof.get('verified_main_collector') is not True or
            str(proof.get('source_run'))!=r['source_run'] or
            str(proof.get('source_attempt'))!=r['source_attempt'] or
            proof.get('source_sha')!=r['source_sha'] or
            proof.get('artifact_sha256') is None or len(proof['artifact_sha256'])!=64):
            raise ValueError('unverified_receipt_provenance')
        published=stamp(proof['artifact_created_at']);observed=stamp(r['observed_at_utc'])
        if not stamp(START)<=observed<=published<=stamp(as_of):
            raise ValueError('invalid_artifact_chronology')
        timely=[]
        for item in r['fixtures']:
            if published<stamp(item['fixture']['kickoff_utc']):timely.append(item)
            else:late+=1
        r['fixtures']=timely;accepted.append(r);rejections.update(r['rejections'])
        artifacts.append({k:proof[k] for k in ('artifact_id','artifact_sha256','artifact_created_at','collector_run','source_run','source_attempt')})
    merged=merge_receipts(accepted)
    return dict(schema='multimodel-holdout-progress-v1',as_of_utc=as_of,registered_start_utc=START,
        baseline_archive_sha=BASELINE_SHA,receipt_count=len(observations),reserved_fixtures=merged['reserved_fixtures'],
        quarantined_fixtures=len(merged['quarantined_fixture_ids']),late_publication_fixtures=late,
        rejections=dict(rejections),artifacts=artifacts,independent_settled_fixtures=0,
        independent_validation_ready=False,calibration_authorized=False,top_eligible=False,
        status='collecting_unvalidated' if observations else 'no_verified_receipts',
        blockers=['training_lineage_and_48h_embargo_unproven','features_hypotheses_and_final_evaluation_not_locked'])
