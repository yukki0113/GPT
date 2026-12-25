import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from pathlib import Path
from threading import Barrier

from tools.autonomous_runtime.time_gate import (
    JST, Decision as D, LocalStore, Outcome as O, Policy, Work, await_window, decide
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


if __name__=="__main__":
    unittest.main()
