import tempfile
import sqlite3
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Barrier

from tools.autonomous_runtime.time_gate import (
    JST, Decision as D, LocalStore, Outcome as O, Policy, Work, await_window, decide,
    SourceStatus as S, classify_source, classify_required_sources
)


def t(h=19, m=0, s=0):
    return datetime(2026, 12, 25, h, m, s, tzinfo=JST)


def policy(**updates):
    values = dict(policy_id="synthetic", version="v1", not_before=t(),
                  start_deadline=t(20), cutoff=t(21), max_wait_seconds=240,
                  retry_interval_seconds=60, max_attempts=3, heartbeat_seconds=300)
    values.update(updates)
    return Policy(**values)


class Clock:
    def __init__(self, now):
        self.now, self.elapsed = now, 0
    def sleep(self, seconds):
        self.now += timedelta(seconds=seconds)
        self.elapsed += seconds


class GateTests(unittest.TestCase):
    def test_exact_boundaries(self):
        p = policy()
        for now, expected in [(t(18,59,59),D.WAIT_TIME),(t(),D.ALLOW),
                              (t(19,59,59),D.ALLOW),(t(20),D.MISSED_WINDOW)]:
            with self.subTest(now=now):
                self.assertEqual(decide(p, now), expected)
        self.assertEqual(decide(p,t(20),started=True),D.ALLOW)
        self.assertEqual(decide(p,t(21),started=True),D.MISSED_WINDOW)

    def test_early_wait(self):
        c = Clock(t(18,57))
        self.assertEqual(await_window(policy(),lambda:c.now,lambda:c.elapsed,c.sleep),D.ALLOW)
        self.assertEqual(c.elapsed,180)

    def test_early_deferred(self):
        c=Clock(t(18,55))
        self.assertEqual(await_window(policy(),lambda:c.now,lambda:c.elapsed,c.sleep),D.DEFERRED_EARLY)
        self.assertEqual(c.elapsed,0)

    def test_clock_errors(self):
        p=policy()
        self.assertEqual(await_window(p,lambda:datetime(2026,12,25,19)),D.CLOCK_ERROR)
        c=Clock(t(18,59))
        def backward(_):
            c.now-=timedelta(seconds=1)
            c.elapsed+=1
        self.assertEqual(await_window(p,lambda:c.now,lambda:c.elapsed,backward),D.CLOCK_ERROR)

    def test_forward_clock_jump(self):
        c=Clock(t(18,59))
        def forward(_):
            c.now+=timedelta(minutes=5)
            c.elapsed+=1
        self.assertEqual(await_window(policy(),lambda:c.now,lambda:c.elapsed,forward),D.CLOCK_ERROR)

    def test_timezone_and_invalid_policy(self):
        self.assertEqual(decide(policy(),t().astimezone(timezone.utc)),D.ALLOW)
        for kw in [dict(not_before=t(21)),dict(max_attempts=0),dict(retry_interval_seconds=-1),
                   dict(cutoff=datetime(2026,12,25,21))]:
            with self.subTest(kw=kw),self.assertRaises(ValueError):
                policy(**kw)

    def test_identity(self):
        w=Work("pre","meeting-1",("2026-12-26","2026-12-27","2026-12-28"),"horse")
        self.assertEqual(w.key,Work(w.operation,w.cycle,w.dates,"other").key)
        self.assertNotEqual(w.key,Work("post",w.cycle,w.dates,"horse").key)
        for dates in [("2026-12-27","2026-12-26"),("2026-12-26","2026-12-26"),("2026-02-30",)]:
            with self.subTest(dates=dates),self.assertRaises(ValueError):
                Work("pre","meeting-1",dates,"horse")


    def test_midnight_and_three_day_identity(self):
        start=t(23,59)
        p=policy(not_before=start,start_deadline=start+timedelta(minutes=2),
                 cutoff=start+timedelta(minutes=10))
        c=Clock(start-timedelta(minutes=1))
        self.assertEqual(await_window(p,lambda:c.now,lambda:c.elapsed,c.sleep),D.ALLOW)
        self.assertEqual(decide(p,start+timedelta(minutes=1)),D.ALLOW)
        self.assertEqual(decide(p,start+timedelta(minutes=2)),D.MISSED_WINDOW)
        w=Work("pre","cycle",("2026-12-26","2026-12-27","2026-12-28"),"horse")
        self.assertNotEqual(w.key,Work("pre","cycle",w.dates[:2],"horse").key)

    def test_source_classification(self):
        for status,kwargs,expected in [
            (404,{},S.INVALID),(404,{"confirmed_expected_missing":True},S.EXPECTED_MISSING),
            (401,{},S.AUTH_ERROR),(403,{},S.AUTH_ERROR),(429,{},S.TRANSPORT_EXHAUSTED),
            (503,{},S.TRANSPORT_EXHAUSTED),(None,{},S.TRANSPORT_EXHAUSTED),
            (200,{},S.INVALID),(200,{"validated":True},S.VALID),
            (200,{"validated":True,"ambiguous_side_effect":True},S.AMBIGUOUS)]:
            with self.subTest(status=status,kwargs=kwargs):
                self.assertIs(classify_source(http_status=status,**kwargs),expected)

    def test_partial_readiness_and_invalid_evidence(self):
        expected=("SED","HJC")
        for observed,outcome in [
            ({"SED":S.VALID,"HJC":S.VALID},O.READY),
            ({"SED":S.VALID,"HJC":S.EXPECTED_MISSING},O.NOT_READY),
            ({"SED":S.AUTH_ERROR,"HJC":S.EXPECTED_MISSING},O.FAILED_SAFE),
            ({"SED":S.VALID},O.FAILED_SAFE),
            ({"SED":S.VALID,"HJC":"VALID"},O.FAILED_SAFE),
            ({"SED":S.VALID,"HJC":S.AMBIGUOUS},O.UNKNOWN)]:
            with self.subTest(observed=observed):
                self.assertIs(classify_required_sources(expected,observed),outcome)


class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store=LocalStore(Path(self.tmp.name)/"synthetic.db")
        self.p=policy()
        self.w=Work("pre","cycle1",("2026-12-26",),"horse")
        self.owner="worker-one"

    def claim(self):
        self.assertEqual(self.store.claim(self.w,self.owner,self.p,t()),D.ALLOW)

    def begin(self):
        self.claim()
        self.assertEqual(self.store.begin_attempt(self.w,self.owner,self.p,t()),D.ALLOW)

    def test_denied_no_state(self):
        self.assertEqual(self.store.claim(self.w,self.owner,self.p,t(18,59)),D.WAIT_TIME)
        self.assertIsNone(self.store.get(self.w))
        self.assertEqual(self.store.claim(self.w,self.owner,self.p,t(20)),D.MISSED_WINDOW)
        self.assertIsNone(self.store.get(self.w))

    def test_concurrent_shared_resource(self):
        w2=Work("post","cycle2",("2026-12-27",),"horse")
        barrier=Barrier(2)
        def run(work,owner):
            barrier.wait()
            return self.store.claim(work,owner,self.p,t())
        with ThreadPoolExecutor(max_workers=2) as ex:
            a=ex.submit(run,self.w,self.owner)
            b=ex.submit(run,w2,"worker-two")
            self.assertCountEqual([a.result(),b.result()],[D.ALLOW,D.BUSY])

    def test_concurrent_same_key(self):
        barrier=Barrier(2)
        def run(owner):
            barrier.wait()
            return self.store.claim(self.w,owner,self.p,t())
        with ThreadPoolExecutor(max_workers=2) as ex:
            a=ex.submit(run,self.owner)
            b=ex.submit(run,"worker-two")
            self.assertCountEqual([a.result(),b.result()],[D.ALLOW,D.BUSY])

    def test_retry_and_complete(self):
        self.begin()
        self.assertEqual(self.store.record_attempt(self.w,self.owner,self.p,t(19,0,1),O.NOT_READY,evidence="synthetic404"),"WAITING_FOR_DATA")
        self.assertEqual(self.store.begin_attempt(self.w,self.owner,self.p,t(19,1)),D.WAITING_FOR_DATA)
        self.assertEqual(self.store.begin_attempt(self.w,self.owner,self.p,t(19,1,1)),D.ALLOW)
        self.assertEqual(self.store.record_attempt(self.w,self.owner,self.p,t(19,1,2),O.READY,evidence="synthetic-ready"),"VERIFYING")
        self.assertEqual(self.store.authorize_publication(self.w,self.owner,self.p,t(19,1,3)),D.ALLOW)
        self.assertEqual(self.store.finish(self.w,self.owner,self.p,t(19,1,4),verified=True,evidence="synthetic-readback"),"COMPLETE")
        self.assertEqual(self.store.claim(self.w,"worker-two",policy(version="v2"),t(19,2)),D.DUPLICATE_COMPLETE)

    def test_retry_exhausted(self):
        p=policy(max_attempts=1)
        self.assertEqual(self.store.claim(self.w,self.owner,p,t()),D.ALLOW)
        self.assertEqual(self.store.begin_attempt(self.w,self.owner,p,t()),D.ALLOW)
        self.assertEqual(self.store.record_attempt(self.w,self.owner,p,t(19,0,1),O.NOT_READY,evidence="synthetic404"),"FAILED_SAFE")

    def test_stale_never_stolen(self):
        self.begin()
        self.assertEqual(self.store.claim(self.w,"worker-two",self.p,t(19,5)),D.NEEDS_REVIEW)
        self.assertEqual(self.store.heartbeat(self.w,self.owner,self.p,t(19,5)),D.NEEDS_REVIEW)
        self.assertEqual(self.store.get(self.w)["owner"],self.owner)
        with self.assertRaises(ValueError):
            self.store.stop_safe(self.w,self.owner,self.p,t(19,5),verified_no_pending=True,evidence="fake")

    def test_unknown_holds_lock(self):
        self.begin()
        self.assertEqual(self.store.record_attempt(self.w,self.owner,self.p,t(19,0,1),O.UNKNOWN,evidence="unknown"),"NEEDS_REVIEW")
        w2=Work("post","cycle2",("2026-12-27",),"horse")
        self.assertEqual(self.store.claim(w2,"worker-two",self.p,t(19,0,2)),D.NEEDS_REVIEW)

    def test_wrong_owner_and_policy(self):
        self.claim()
        with self.assertRaises(ValueError):
            self.store.begin_attempt(self.w,"worker-two",self.p,t())
        with self.assertRaises(ValueError):
            self.store.begin_attempt(self.w,self.owner,policy(version="v2"),t())
        self.assertEqual(self.store.get(self.w)["attempts"],0)

    def test_late_queue_and_safe_stop(self):
        p=policy(start_deadline=t(19,2))
        self.assertEqual(self.store.claim(self.w,self.owner,p,t()),D.ALLOW)
        self.assertEqual(self.store.begin_attempt(self.w,self.owner,p,t(19,2)),D.MISSED_WINDOW)
        self.assertEqual(self.store.stop_safe(self.w,self.owner,p,t(19,2),verified_no_pending=True,evidence="no-dispatch"),"FAILED_SAFE")

    def test_publish_cutoff_and_intent(self):
        p=policy(cutoff=t(19,2),start_deadline=t(19,1))
        self.assertEqual(self.store.claim(self.w,self.owner,p,t()),D.ALLOW)
        self.assertEqual(self.store.begin_attempt(self.w,self.owner,p,t()),D.ALLOW)
        self.store.record_attempt(self.w,self.owner,p,t(19,0,1),O.READY,evidence="ready")
        self.assertEqual(self.store.authorize_publication(self.w,self.owner,p,t(19,2)),D.MISSED_WINDOW)
        with self.assertRaises(ValueError):
            self.store.finish(self.w,self.owner,p,t(19,2),verified=True,evidence="unsafe")

    def test_readback_after_cutoff(self):
        p=policy(cutoff=t(19,2),start_deadline=t(19,1))
        self.assertEqual(self.store.claim(self.w,self.owner,p,t()),D.ALLOW)
        self.assertEqual(self.store.begin_attempt(self.w,self.owner,p,t()),D.ALLOW)
        self.store.record_attempt(self.w,self.owner,p,t(19,0,1),O.READY,evidence="ready")
        self.assertEqual(self.store.authorize_publication(self.w,self.owner,p,t(19,1,59)),D.ALLOW)
        self.assertEqual(self.store.authorize_publication(self.w,self.owner,p,t(19,1,59)),D.NEEDS_REVIEW)
        self.assertEqual(self.store.finish(self.w,self.owner,p,t(19,2,1),verified=True,evidence="readback"),"COMPLETE")


    def test_other_work_stale_uses_original_ttl(self):
        self.claim()
        w2=Work("post","cycle2",("2026-12-27",),"horse")
        self.assertEqual(self.store.claim(w2,"worker-two",policy(heartbeat_seconds=1),t(19,0,2)),D.BUSY)
        self.assertEqual(self.store.claim(w2,"worker-two",policy(heartbeat_seconds=900),t(19,5)),D.NEEDS_REVIEW)

    def test_restart_after_dispatch_intent_or_write(self):
        for state in ("CLAIMED","RUNNING","PUBLISH_INTENT"):
            with self.subTest(state=state):
                w=Work("pre",state,("2026-12-26",),state)
                self.assertEqual(self.store.claim(w,self.owner,self.p,t()),D.ALLOW)
                if state!="CLAIMED":
                    self.assertEqual(self.store.begin_attempt(w,self.owner,self.p,t()),D.ALLOW)
                if state=="PUBLISH_INTENT":
                    self.store.record_attempt(w,self.owner,self.p,t(19,0,1),O.READY,evidence="ready")
                    self.assertEqual(self.store.authorize_publication(w,self.owner,self.p,t(19,0,2)),D.ALLOW)
                restarted=LocalStore(self.store.path)
                before=restarted.get(w)
                self.assertEqual(restarted.claim(w,"replacement",self.p,t(19,0,3)),D.BUSY)
                self.assertEqual(restarted.claim(w,"replacement",self.p,t(19,6)),D.NEEDS_REVIEW)
                self.assertEqual(restarted.get(w),before)

    def test_retry_at_cutoff_no_retry(self):
        p=policy(start_deadline=t(19,0,30),cutoff=t(19,1,1))
        self.assertEqual(self.store.claim(self.w,self.owner,p,t()),D.ALLOW)
        self.assertEqual(self.store.begin_attempt(self.w,self.owner,p,t()),D.ALLOW)
        self.assertEqual(self.store.record_attempt(self.w,self.owner,p,t(19,0,1),O.NOT_READY,evidence="missing"),"FAILED_SAFE")
        self.assertEqual(self.store.begin_attempt(self.w,self.owner,p,t(19,1,1)),D.NEEDS_REVIEW)
        self.assertEqual(self.store.get(self.w)["attempts"],1)

    def test_uncertain_publication_cannot_release(self):
        self.begin()
        self.store.record_attempt(self.w,self.owner,self.p,t(19,0,1),O.READY,evidence="ready")
        self.store.authorize_publication(self.w,self.owner,self.p,t(19,0,2))
        with self.assertRaises(ValueError):
            self.store.stop_safe(self.w,self.owner,self.p,t(19,0,3),verified_no_pending=True,evidence="fake")
        self.assertEqual(self.store.finish(self.w,self.owner,self.p,t(19,0,4),verified=False,evidence="unknown"),"NEEDS_REVIEW")
        self.assertEqual(self.store.claim(self.w,"replacement",self.p,t(19,0,5)),D.NEEDS_REVIEW)

    def test_existing_schema_fails_closed(self):
        path=Path(self.tmp.name)/"old.db"
        with sqlite3.connect(path) as conn:
            conn.execute("CREATE TABLE jobs(key TEXT PRIMARY KEY)")
        with self.assertRaisesRegex(ValueError,"unsupported synthetic ledger schema"):
            LocalStore(path)


if __name__=="__main__":
    unittest.main()
