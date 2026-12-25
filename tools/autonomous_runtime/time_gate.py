"""Autonomous runtime gate. Standard library only; no external I/O.

The SQLite backend is a synthetic, single-machine reference implementation.
A caller must recheck authorization at the actual side-effect boundary.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
import time
from contextlib import closing
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
from enum import Enum
from pathlib import Path
from typing import Callable
from zoneinfo import ZoneInfo

JST = ZoneInfo("Asia/Tokyo")
UTC = timezone.utc
TOKEN = re.compile(r"[A-Za-z0-9_.-]{1,96}\Z")


def utc(value: datetime) -> datetime:
    if not isinstance(value, datetime) or value.utcoffset() is None:
        raise ValueError("aware datetime required")
    return value.astimezone(UTC)


def token(value: str) -> str:
    if not isinstance(value, str) or not TOKEN.fullmatch(value):
        raise ValueError("invalid identifier")
    return value


def seconds(value: int, minimum: int = 0) -> int:
    if type(value) is not int or not minimum <= value <= 86400:
        raise ValueError("invalid seconds/count")
    return value


@dataclass(frozen=True)
class Work:
    operation: str
    cycle: str
    dates: tuple[str, ...]
    resource: str

    def __post_init__(self):
        for x in (self.operation, self.cycle, self.resource):
            token(x)
        if not isinstance(self.dates, tuple) or not self.dates:
            raise ValueError("explicit dates required")
        if any(not isinstance(x, str) or date.fromisoformat(x).isoformat() != x for x in self.dates):
            raise ValueError("dates must be YYYY-MM-DD")
        if tuple(sorted(set(self.dates))) != self.dates:
            raise ValueError("dates must be unique and ordered")

    @property
    def key(self) -> str:
        # Neither request/Issue/run ID, resource, nor policy revision changes identity.
        return hashlib.sha256(json.dumps([self.operation, self.cycle, self.dates],
                                         separators=(",", ":")).encode()).hexdigest()


@dataclass(frozen=True)
class Policy:
    policy_id: str
    version: str
    not_before: datetime
    start_deadline: datetime
    cutoff: datetime
    max_wait_seconds: int
    retry_interval_seconds: int
    max_attempts: int
    heartbeat_seconds: int

    def __post_init__(self):
        token(self.policy_id)
        token(self.version)
        if not utc(self.not_before) < utc(self.start_deadline) <= utc(self.cutoff):
            raise ValueError("invalid execution window")
        seconds(self.max_wait_seconds)
        seconds(self.retry_interval_seconds, 1)
        seconds(self.max_attempts, 1)
        seconds(self.heartbeat_seconds, 1)

    @property
    def fingerprint(self) -> str:
        return hashlib.sha256(json.dumps([
            self.policy_id, self.version, utc(self.not_before).isoformat(),
            utc(self.start_deadline).isoformat(), utc(self.cutoff).isoformat(),
            self.max_wait_seconds, self.retry_interval_seconds,
            self.max_attempts, self.heartbeat_seconds
        ], separators=(",", ":")).encode()).hexdigest()


class Decision(str, Enum):
    ALLOW = "ALLOW"
    WAIT_TIME = "WAIT_TIME"
    DEFERRED_EARLY = "DEFERRED_EARLY"
    MISSED_WINDOW = "MISSED_WINDOW"
    WAITING_FOR_DATA = "WAITING_FOR_DATA"
    RETRY_EXHAUSTED = "RETRY_EXHAUSTED"
    BUSY = "BUSY"
    DUPLICATE_COMPLETE = "DUPLICATE_COMPLETE"
    NEEDS_REVIEW = "NEEDS_REVIEW"
    CLOCK_ERROR = "CLOCK_ERROR"


def decide(policy: Policy, now: datetime, *, started: bool = False) -> Decision:
    """Only new side effects are gated; readback/terminal accounting is separate."""
    now = utc(now)
    limit = utc(policy.cutoff if started else policy.start_deadline)
    if now >= limit:
        return Decision.MISSED_WINDOW
    if now < utc(policy.not_before):
        return Decision.WAIT_TIME
    return Decision.ALLOW


def await_window(policy: Policy, clock: Callable[[], datetime],
                 monotonic: Callable[[], float] = time.monotonic,
                 sleep: Callable[[float], None] = time.sleep) -> Decision:
    """Wait within the configured budget, recheck real wall time, never dispatch."""
    try:
        start = monotonic()
        previous = utc(clock())
        initial_wall = previous
        if not math.isfinite(start):
            return Decision.CLOCK_ERROR
        last_mono = start
        # Bounded number of polls even with a broken injected sleeper/clock.
        for _ in range(policy.max_wait_seconds + 2):
            now_mono = monotonic()
            now = utc(clock())
            if not math.isfinite(now_mono) or now_mono < last_mono or now < previous:
                return Decision.CLOCK_ERROR
            # Reject wall/monotonic divergence rather than allow a forward clock jump.
            if abs((now - initial_wall).total_seconds() - (now_mono - start)) > 2:
                return Decision.CLOCK_ERROR
            if now_mono - start > policy.max_wait_seconds and previous < utc(policy.not_before):
                return Decision.DEFERRED_EARLY
            last_mono, previous = now_mono, now
            decision = decide(policy, now)
            if decision != Decision.WAIT_TIME:
                return decision
            remaining = policy.max_wait_seconds - (now_mono - start)
            needed = (utc(policy.not_before) - now).total_seconds()
            if needed > remaining or remaining <= 0:
                return Decision.DEFERRED_EARLY
            sleep(min(needed, remaining, 30))
        return Decision.CLOCK_ERROR
    except Exception:
        return Decision.CLOCK_ERROR


class Outcome(str, Enum):
    NOT_READY = "NOT_READY"       # verified expected availability only
    READY = "READY"               # acquisition ready, NOT end-to-end COMPLETE
    FAILED_SAFE = "FAILED_SAFE"   # known no ambiguous side effect
    UNKNOWN = "UNKNOWN"           # ambiguous external outcome


class SourceStatus(str, Enum):
    VALID = "VALID"
    EXPECTED_MISSING = "EXPECTED_MISSING"
    AUTH_ERROR = "AUTH_ERROR"
    TRANSPORT_EXHAUSTED = "TRANSPORT_EXHAUSTED"
    INVALID = "INVALID"
    AMBIGUOUS = "AMBIGUOUS"


def classify_source(*, http_status: int | None, validated: bool = False,
                    confirmed_expected_missing: bool = False,
                    ambiguous_side_effect: bool = False) -> SourceStatus:
    """Synthetic classifier. Caller must establish actual endpoint/date and validity.

    An HTTP 404 alone is never evidence of publication timing. Transport retries
    belong to the acquisition adapter; do not turn them into data-ready retries.
    """
    if ambiguous_side_effect:
        return SourceStatus.AMBIGUOUS
    if http_status in (401, 403):
        return SourceStatus.AUTH_ERROR
    if http_status == 404 and confirmed_expected_missing:
        return SourceStatus.EXPECTED_MISSING
    if http_status is None or http_status == 429 or 500 <= http_status <= 599:
        return SourceStatus.TRANSPORT_EXHAUSTED
    if http_status == 200 and validated:
        return SourceStatus.VALID
    return SourceStatus.INVALID


def classify_required_sources(expected: tuple[str, ...], observed: dict[str, SourceStatus]) -> Outcome:
    """All required files must validate; missing/extra evidence is not readiness."""
    if any(value is SourceStatus.AMBIGUOUS for value in observed.values()):
        return Outcome.UNKNOWN
    if not expected or len(set(expected)) != len(expected) or set(expected) != set(observed):
        return Outcome.FAILED_SAFE
    if any(not isinstance(value, SourceStatus) or value not in
           (SourceStatus.VALID, SourceStatus.EXPECTED_MISSING) for value in observed.values()):
        return Outcome.FAILED_SAFE
    if any(value is SourceStatus.EXPECTED_MISSING for value in observed.values()):
        return Outcome.NOT_READY
    return Outcome.READY


class LocalStore:
    """SQLite reference only. No automatic recovery or stale claim stealing."""
    def __init__(self, path: str | Path):
        self.path = str(path)
        if self.path == ":memory:":
            raise ValueError("use a dedicated synthetic file")
        with closing(self._connect()) as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS jobs(
                key TEXT PRIMARY KEY, resource TEXT NOT NULL, owner TEXT NOT NULL,
                policy TEXT NOT NULL, heartbeat_seconds INTEGER NOT NULL,
                state TEXT NOT NULL, updated TEXT NOT NULL,
                attempts INTEGER NOT NULL DEFAULT 0, retry_at TEXT,
                receipt TEXT, revision INTEGER NOT NULL DEFAULT 1)""")
            if "heartbeat_seconds" not in {row["name"] for row in conn.execute("PRAGMA table_info(jobs)")}:
                raise ValueError("unsupported synthetic ledger schema; do not migrate active claims")
            conn.execute("""CREATE UNIQUE INDEX IF NOT EXISTS active_resource
                ON jobs(resource) WHERE state NOT IN ('COMPLETE','FAILED_SAFE')""")

    def _connect(self):
        conn = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        conn.row_factory = sqlite3.Row
        return conn

    def _transaction(self, action):
        conn = self._connect()
        try:
            conn.execute("BEGIN IMMEDIATE")
            result = action(conn)
            conn.commit()
            return result
        except BaseException:
            conn.rollback()
            raise
        finally:
            conn.close()

    def _get(self, conn, work, owner, policy):
        row = conn.execute("SELECT * FROM jobs WHERE key=?", (work.key,)).fetchone()
        if row is None or row["owner"] != token(owner) or row["resource"] != work.resource or row["policy"] != policy.fingerprint:
            raise ValueError("claim ownership/policy mismatch")
        return row

    @staticmethod
    def _stale(row, now):
        elapsed = utc(now) - datetime.fromisoformat(row["updated"])
        return elapsed < timedelta(0) or elapsed >= timedelta(seconds=row["heartbeat_seconds"])

    def get(self, work: Work):
        conn = self._connect()
        try:
            row = conn.execute("SELECT * FROM jobs WHERE key=?", (work.key,)).fetchone()
            return dict(row) if row else None
        finally:
            conn.close()

    def claim(self, work: Work, owner: str, policy: Policy, now: datetime) -> Decision:
        owner, now = token(owner), utc(now)
        def action(conn):
            row = conn.execute("SELECT * FROM jobs WHERE key=?", (work.key,)).fetchone()
            if row:
                if row["state"] == "COMPLETE":
                    return Decision.DUPLICATE_COMPLETE
                # Never implicitly resume even for same nonce; use explicit transition.
                if row["state"] in ("FAILED_SAFE", "NEEDS_REVIEW") or row["policy"] != policy.fingerprint or self._stale(row, now):
                    return Decision.NEEDS_REVIEW
                return Decision.BUSY
            other = conn.execute("SELECT * FROM jobs WHERE resource=? AND state NOT IN ('COMPLETE','FAILED_SAFE')", (work.resource,)).fetchone()
            if other:
                # Owner policy may differ: do not use contender's TTL to steal or release.
                return Decision.NEEDS_REVIEW if other["state"] == "NEEDS_REVIEW" or self._stale(other, now) else Decision.BUSY
            d = decide(policy, now)
            if d != Decision.ALLOW:
                return d
            conn.execute("INSERT INTO jobs(key,resource,owner,policy,heartbeat_seconds,state,updated) VALUES(?,?,?,?,?,?,?)",
                         (work.key, work.resource, owner, policy.fingerprint, policy.heartbeat_seconds, "CLAIMED", now.isoformat()))
            return Decision.ALLOW
        return self._transaction(action)

    def begin_attempt(self, work: Work, owner: str, policy: Policy, now: datetime) -> Decision:
        now = utc(now)
        def action(conn):
            row = self._get(conn, work, owner, policy)
            if row["state"] not in ("CLAIMED", "WAITING_FOR_DATA") or self._stale(row, now):
                return Decision.NEEDS_REVIEW
            d = decide(policy, now, started=row["attempts"] > 0)
            if d != Decision.ALLOW:
                return d
            if row["attempts"] >= policy.max_attempts:
                return Decision.RETRY_EXHAUSTED
            if row["retry_at"] and now < datetime.fromisoformat(row["retry_at"]):
                return Decision.WAITING_FOR_DATA
            conn.execute("UPDATE jobs SET state='RUNNING', attempts=attempts+1, updated=?, retry_at=NULL, revision=revision+1 WHERE key=?",
                         (now.isoformat(), work.key))
            return Decision.ALLOW
        return self._transaction(action)

    def record_attempt(self, work: Work, owner: str, policy: Policy, now: datetime,
                       outcome: Outcome, *, evidence: str):
        """Evidence is an opaque synthetic receipt identifier, not credentials/data."""
        now, evidence = utc(now), token(evidence)
        if not isinstance(outcome, Outcome):
            raise ValueError("typed outcome required")
        def action(conn):
            row = self._get(conn, work, owner, policy)
            if row["state"] != "RUNNING":
                raise ValueError("no active attempt")
            retry_at = None
            if self._stale(row, now) or outcome == Outcome.UNKNOWN:
                state = "NEEDS_REVIEW"
            elif outcome == Outcome.NOT_READY:
                next_time = now + timedelta(seconds=policy.retry_interval_seconds)
                if row["attempts"] < policy.max_attempts and next_time < utc(policy.cutoff):
                    state, retry_at = "WAITING_FOR_DATA", next_time.isoformat()
                else:
                    state = "FAILED_SAFE"
            elif outcome == Outcome.READY:
                state = "VERIFYING"
            else:
                state = "FAILED_SAFE"
            conn.execute("UPDATE jobs SET state=?, updated=?, retry_at=?, receipt=?, revision=revision+1 WHERE key=?",
                         (state, now.isoformat(), retry_at, evidence, work.key))
            return state
        return self._transaction(action)

    def authorize_publication(self, work: Work, owner: str, policy: Policy,
                              now: datetime) -> Decision:
        """Record write-ahead intent. Caller must immediately recheck cutoff and owner."""
        now = utc(now)
        def action(conn):
            row = self._get(conn, work, owner, policy)
            if row["state"] != "VERIFYING" or self._stale(row, now):
                return Decision.NEEDS_REVIEW
            d = decide(policy, now, started=True)
            if d == Decision.ALLOW:
                conn.execute("UPDATE jobs SET state='PUBLISH_INTENT', updated=?, revision=revision+1 WHERE key=?",
                             (now.isoformat(), work.key))
            return d
        return self._transaction(action)

    def finish(self, work: Work, owner: str, policy: Policy, now: datetime,
               *, verified: bool, evidence: str):
        """Terminal readback may occur after cutoff; ambiguity holds the lock."""
        now, evidence = utc(now), token(evidence)
        if type(verified) is not bool:
            raise ValueError("explicit verification required")
        def action(conn):
            row = self._get(conn, work, owner, policy)
            if row["state"] != "PUBLISH_INTENT":
                raise ValueError("publication intent required")
            state = "COMPLETE" if verified and not self._stale(row, now) else "NEEDS_REVIEW"
            conn.execute("UPDATE jobs SET state=?, updated=?, receipt=?, revision=revision+1 WHERE key=?",
                         (state, now.isoformat(), evidence, work.key))
            return state
        return self._transaction(action)

    def heartbeat(self, work: Work, owner: str, policy: Policy, now: datetime) -> Decision:
        now = utc(now)
        def action(conn):
            row = self._get(conn, work, owner, policy)
            if row["state"] in ("COMPLETE", "FAILED_SAFE", "NEEDS_REVIEW") or self._stale(row, now):
                return Decision.NEEDS_REVIEW
            conn.execute("UPDATE jobs SET updated=?, revision=revision+1 WHERE key=?", (now.isoformat(), work.key))
            return Decision.ALLOW
        return self._transaction(action)

    def stop_safe(self, work: Work, owner: str, policy: Policy, now: datetime,
                  *, verified_no_pending: bool, evidence: str):
        """Release only a known quiescent claim; never release uncertain writes."""
        now, evidence = utc(now), token(evidence)
        if verified_no_pending is not True:
            raise ValueError("confirmation required")
        def action(conn):
            row = self._get(conn, work, owner, policy)
            if row["state"] not in ("CLAIMED", "WAITING_FOR_DATA", "VERIFYING") or self._stale(row, now):
                raise ValueError("unsafe release")
            conn.execute("UPDATE jobs SET state='FAILED_SAFE', updated=?, receipt=?, revision=revision+1 WHERE key=?",
                         (now.isoformat(), evidence, work.key))
            return "FAILED_SAFE"
        return self._transaction(action)
