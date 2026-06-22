#!/usr/bin/env python3
"""
Re-fetch bug issues for repos where label discovery revealed non-standard labels.
Only touches raw.bug_issues — PRs and releases are unchanged.

Usage:
    .venv/bin/python scripts/patch_bug_issues.py
"""
import asyncio
import os
import signal
import subprocess
import sys
from pathlib import Path

import aiohttp
import duckdb
import pandas as pd
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
sys.path.insert(0, str(Path(__file__).parent))
import ingest

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set")

DB_PATH   = Path(__file__).parent.parent / "data" / "warehouse.duckdb"
CSV_PATH  = Path(__file__).parent.parent / "data" / "bug_issues_patch.csv"
SESSION_TIMEOUT = aiohttp.ClientTimeout(total=120, connect=10, sock_read=90)

# Only repos that have new/corrected label mappings AND currently 0 issues
PATCH_SLUGS = [
    # Go
    "DataDog/datadog-agent", "containers/image", "dexidp/dex",
    "element-hq/dendrite", "k3s-io/k3s", "kubernetes/autoscaler",
    "projectdiscovery/cdncheck", "projectdiscovery/subfinder",
    "prometheus/prometheus", "restic/restic", "spf13/cobra", "spf13/viper",
    "traefik/traefik",
    # Java
    "DependencyTrack/dependency-track", "NationalSecurityAgency/ghidra",
    "OpenAPITools/openapi-generator", "alibaba/nacos", "antlr/antlr4",
    "apache/dubbo", "apache/hbase", "apache/incubator-seata",
    "arduino/Arduino", "bazelbuild/bazel", "eclipse-ee4j/jersey",
    "elastic/elasticsearch", "google/dagger", "google/guava", "google/gson",
    "junit-team/junit-framework", "keycloak/keycloak", "ktorio/ktor",
    "liquibase/liquibase", "micronaut-projects/micronaut-core", "netty/netty",
    "quarkusio/quarkus", "robolectric/robolectric",
    "spring-projects/spring-framework", "spring-projects/spring-security",
    "testcontainers/testcontainers-java",
    # JavaScript / TypeScript
    "axios/axios", "babel/babel", "chartjs/Chart.js", "kenwheeler/slick",
    "moment/moment", "prisma/prisma", "supabase/supabase", "vuejs/core",
    # Python
    "conda/conda", "keras-team/keras-hub", "kivy/kivy",
    "pydantic/pydantic", "pytest-dev/pytest", "scikit-learn/scikit-learn",
    # Rust
    "RustPython/RustPython", "alacritty/alacritty", "asterinas/asterinas",
    "clap-rs/clap", "foundry-rs/foundry", "helix-editor/helix",
    "hyperium/hyper", "nushell/nushell", "reacherhq/check-if-email-exists",
    "rust-lang/rust-analyzer", "rust-lang/rustfmt", "rust-num/num",
    "rust-windowing/winit", "seanmonstar/reqwest", "tokio-rs/tracing",
]


def kill_db_lock_holders() -> None:
    """Kill any Python 3.14 process holding the DuckDB file open."""
    try:
        result = subprocess.run(
            ["lsof", str(DB_PATH)], capture_output=True, text=True
        )
        for line in result.stdout.splitlines()[1:]:
            parts = line.split()
            if len(parts) > 1:
                pid = int(parts[1])
                if pid != os.getpid():
                    try:
                        os.kill(pid, signal.SIGTERM)
                        print(f"  Killed lock-holding PID {pid}", flush=True)
                    except ProcessLookupError:
                        pass
    except Exception:
        pass


def write_to_db(df: "pd.DataFrame") -> None:
    """Write patched rows to DuckDB. Separated so it can be re-run without re-fetching."""
    kill_db_lock_holders()
    import time; time.sleep(1)  # let OS release the lock
    conn = duckdb.connect(str(DB_PATH))
    for slug in PATCH_SLUGS:
        conn.execute("DELETE FROM raw.bug_issues WHERE repo_slug = ?", [slug])
    conn.execute("INSERT INTO raw.bug_issues SELECT * FROM df")
    total = conn.execute("SELECT COUNT(*) FROM raw.bug_issues").fetchone()[0]
    repos = conn.execute("SELECT COUNT(DISTINCT repo_slug) FROM raw.bug_issues").fetchone()[0]
    conn.close()
    print(f"  raw.bug_issues: {total:,} rows total across {repos} repos")


async def _main() -> None:
    # Resume from CSV if a previous fetch completed but the DB write failed
    if CSV_PATH.exists():
        print(f"Found {CSV_PATH.name} — skipping fetch, writing to DB directly …")
        df = pd.read_csv(CSV_PATH)
        print(f"  {len(df):,} rows loaded from CSV")
        write_to_db(df)
        CSV_PATH.unlink()
        print("Done.")
        return

    search_sem = asyncio.Semaphore(1)
    sem = asyncio.Semaphore(ingest.CONCURRENCY)
    rl  = ingest.RateLimiter()

    all_rows: list = []
    connector = aiohttp.TCPConnector(limit=ingest.CONCURRENCY + 4, ttl_dns_cache=300)
    async with aiohttp.ClientSession(
        headers=ingest.HEADERS, connector=connector, timeout=SESSION_TIMEOUT
    ) as session:
        for i, slug in enumerate(PATCH_SLUGS, 1):
            owner, repo = slug.split("/", 1)
            print(f"[{i:02d}/{len(PATCH_SLUGS)}] {slug} …", flush=True)
            try:
                rows = await ingest.fetch_bug_issues(session, search_sem, owner, repo)
            except Exception as exc:
                print(f"  ERROR: {exc}", flush=True)
                continue
            all_rows.extend(rows)
            print(f"  issues={len(rows)}", flush=True)

    print(f"\nTotal new bug issue rows: {len(all_rows):,}")

    df = pd.DataFrame(all_rows)
    df.to_csv(CSV_PATH, index=False)
    print(f"Saved to {CSV_PATH.name} (safety net — re-run script to retry DB write if needed)")

    print(f"Writing to {DB_PATH} …")
    write_to_db(df)
    CSV_PATH.unlink()
    print("Done.")


if __name__ == "__main__":
    asyncio.run(_main())
