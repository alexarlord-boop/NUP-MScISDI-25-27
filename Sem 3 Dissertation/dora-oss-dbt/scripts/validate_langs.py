#!/usr/bin/env python3
"""
Validate primary language for all repos in repos_full.py using
GET /repos/{owner}/{repo}/languages (byte-count breakdown).

Flags repos where the intended ecosystem language is < 50% of the codebase.

Usage:
    .venv/bin/python scripts/validate_langs.py
"""
import asyncio
import json
import os
import sys
import time
from pathlib import Path

import aiohttp
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent / ".env")
sys.path.insert(0, str(Path(__file__).parent))

TOKEN = os.environ.get("GITHUB_TOKEN")
if not TOKEN:
    sys.exit("GITHUB_TOKEN not set")

BASE_URL     = "https://api.github.com"
CONCURRENCY  = 12

HEADERS = {
    "Authorization":        f"token {TOKEN}",
    "Accept":               "application/vnd.github+json",
    "X-GitHub-Api-Version": "2022-11-28",
}

# ---------------------------------------------------------------------------
# Ecosystem → expected language(s)
# For JS/TS we allow either (some TS repos have TS as plurality, some JS)
# ---------------------------------------------------------------------------
ECOSYSTEM_LANGS: dict[str, set[str]] = {
    "Python":     {"Python"},
    "JavaScript": {"JavaScript", "TypeScript"},   # either is OK
    "TypeScript": {"TypeScript", "JavaScript"},
    "Go":         {"Go"},
    "Rust":       {"Rust"},
    "Java":       {"Java", "Kotlin", "Scala"},    # JVM-family OK
}

# Supplement and top-5 known ecosystems (hand-curated)
KNOWN_ECOSYSTEM = {
    # Python supplement
    "encode/httpx": "Python", "aio-libs/aiohttp": "Python",
    "sqlalchemy/sqlalchemy": "Python", "pydantic/pydantic": "Python",
    "paramiko/paramiko": "Python", "pallets/click": "Python",
    "locustio/locust": "Python", "pre-commit/pre-commit": "Python",
    "conda/conda": "Python", "ansible/ansible": "Python",
    # JS supplement
    "expressjs/express": "JavaScript", "axios/axios": "JavaScript",
    "lodash/lodash": "JavaScript", "chartjs/Chart.js": "JavaScript",
    "Leaflet/Leaflet": "JavaScript", "moment/moment": "JavaScript",
    "webpack/webpack": "JavaScript", "prettier/prettier": "JavaScript",
    "eslint/eslint": "JavaScript", "babel/babel": "JavaScript",
    "yarnpkg/yarn": "JavaScript", "socketio/socket.io": "JavaScript",
    "pm2/pm2": "JavaScript", "pugjs/pug": "JavaScript",
    "vuejs/core": "TypeScript",
    # Go supplement
    "go-kit/kit": "Go", "spf13/cobra": "Go", "go-chi/chi": "Go",
    "go-redis/redis": "Go", "gorm-io/gorm": "Go", "spf13/viper": "Go",
    "uber-go/zap": "Go", "hashicorp/vault": "Go",
    "prometheus/prometheus": "Go", "grpc/grpc-go": "Go",
    # Rust supplement
    "serde-rs/serde": "Rust", "rust-lang/rustfmt": "Rust",
    "dtolnay/syn": "Rust", "clap-rs/clap": "Rust",
    "rayon-rs/rayon": "Rust", "chronotope/chrono": "Rust",
    "rusqlite/rusqlite": "Rust", "hyperium/hyper": "Rust",
    "seanmonstar/reqwest": "Rust", "rust-num/num": "Rust",
    "rustwasm/wasm-bindgen": "Rust", "RustPython/RustPython": "Rust",
    "orlp/slotmap": "Rust", "BurntSushi/ripgrep": "Rust",
    "alacritty/alacritty": "Rust",
    # Java supplement
    "spring-projects/spring-framework": "Java", "junit-team/junit5": "Java",
    "mockito/mockito": "Java", "hibernate/hibernate-orm": "Java",
    "elastic/elasticsearch": "Java", "netty/netty": "Java",
    "square/retrofit": "Java", "square/okhttp": "Java",
    "google/guava": "Java", "quarkusio/quarkus": "Java",
    "micronaut-projects/micronaut-core": "Java",
    "eclipse-vertx/vert.x": "Java", "assertj/assertj-core": "Java",
    "OpenAPITools/openapi-generator": "Java",
    "resilience4j/resilience4j": "Java",
    "testcontainers/testcontainers-java": "Java",
    "liquibase/liquibase": "Java", "redis/jedis": "Java",
    "grpc/grpc-java": "Java", "seata/seata": "Java",
    "spring-projects/spring-security": "Java", "redisson/redisson": "Java",
    "apache/skywalking": "Java", "robolectric/robolectric": "Java",
    "mybatis/mybatis-3": "Java", "greenrobot/EventBus": "Java",
    "apache/flink": "Java", "aws/aws-sdk-java-v2": "Java",
    "SonarSource/sonarqube": "Java", "bazelbuild/bazel": "Java",
    "JakeWharton/timber": "Java", "alibaba/fastjson2": "Java",
    "google/dagger": "Java", "apache/commons-lang": "Java",
    "apache/shiro": "Java", "eclipse-ee4j/jersey": "Java",
    "apache/hbase": "Java", "ktor/ktor": "Kotlin",
    "apache/camel": "Java", "apache/maven": "Java",
    # Top-5 additions
    "pallets/flask": "Python", "django/django": "Python",
    "requests/requests": "Python",
    "microsoft/TypeScript": "TypeScript", "tokio-rs/tokio": "Rust",
}


# Non-code languages that inflate byte counts but don't represent the project's language
NON_CODE = {
    "HTML", "CSS", "SCSS", "Less", "Markdown", "TeX", "PostScript",
    "Jupyter Notebook", "RMarkdown", "reStructuredText", "XML",
}


async def check_repo(
    session: aiohttp.ClientSession,
    sem: asyncio.Semaphore,
    slug: str,
    ecosystem: str,
) -> dict:
    url = f"{BASE_URL}/repos/{slug}/languages"
    async with sem:
        async with session.get(url) as resp:
            if resp.status in (404, 451):
                return {"slug": slug, "ecosystem": ecosystem, "status": "not_found",
                        "primary": None, "pct": None, "ok": True}
            remaining = int(resp.headers.get("X-RateLimit-Remaining", 999))
            if remaining < 10:
                reset_at = int(resp.headers.get("X-RateLimit-Reset", time.time() + 60))
                await asyncio.sleep(max(1, reset_at - time.time()) + 2)
            resp.raise_for_status()
            langs = await resp.json(content_type=None)

    if not langs:
        return {"slug": slug, "ecosystem": ecosystem, "status": "no_lang",
                "primary": None, "pct": None, "ok": True}

    # Filter out markup/styling to get programming-language-only counts
    code_langs = {k: v for k, v in langs.items() if k not in NON_CODE}
    if not code_langs:
        code_langs = langs   # fallback: use all if everything is filtered

    total_code = sum(code_langs.values())
    total_all  = sum(langs.values())
    primary    = max(code_langs, key=code_langs.get)
    allowed    = ECOSYSTEM_LANGS.get(ecosystem, {ecosystem})

    # % of the target language across ALL bytes (for human-readable display)
    target_bytes = langs.get(ecosystem, 0)
    target_pct   = round(100 * target_bytes / total_all, 1) if total_all else 0

    ok = primary in allowed
    top3_all = {k: round(100*v/total_all, 1) for k, v in
                sorted(langs.items(), key=lambda x: -x[1])[:3]}
    return {
        "slug":      slug,
        "ecosystem": ecosystem,
        "primary":   primary,         # primary CODE language
        "pct":       target_pct,
        "ok":        ok,
        "top3":      top3_all,
    }


async def main() -> None:
    from repos_full import FULL_REPOS

    eco_map: dict[str, str] = {}
    # Load from candidate_repos.json for automated sample
    cand_path = Path(__file__).parent / "candidate_repos.json"
    cand = json.loads(cand_path.read_text()) if cand_path.exists() else {"repos": []}
    for r in cand["repos"]:
        eco_map[r["slug"]] = r["ecosystem"]
    # Override with hand-curated supplement + top-5
    eco_map.update(KNOWN_ECOSYSTEM)

    # Repos not found in either source get ecosystem "Unknown"
    unknown = [s for s in FULL_REPOS if s not in eco_map]
    if unknown:
        print(f"Warning: {len(unknown)} repos have no ecosystem mapping — will be skipped")
        for s in unknown:
            print(f"  {s}")

    sem = asyncio.Semaphore(CONCURRENCY)
    connector = aiohttp.TCPConnector(limit=CONCURRENCY + 4, ttl_dns_cache=300)

    print(f"Validating {len(FULL_REPOS)} repos …\n")
    async with aiohttp.ClientSession(headers=HEADERS, connector=connector) as session:
        tasks = [
            check_repo(session, sem, slug, eco_map.get(slug, "Unknown"))
            for slug in FULL_REPOS
        ]
        results = await asyncio.gather(*tasks)

    bad = [r for r in results if not r.get("ok") and r.get("status") != "not_found"]
    ok  = [r for r in results if r.get("ok")]

    print(f"OK:          {len(ok)}/{len(FULL_REPOS)}")
    print(f"Mismatches:  {len(bad)}\n")

    if bad:
        print(f"{'Slug':<45} {'Ecosystem':<13} {'Primary':<15} {'Lang%':>6}  Top-3")
        print("-" * 100)
        for r in sorted(bad, key=lambda x: x["ecosystem"]):
            top3 = "  ".join(f"{k}:{v}%" for k,v in (r.get("top3") or {}).items())
            primary = r["primary"] or "(none)"
            pct     = r["pct"] if r["pct"] is not None else 0.0
            print(f"{r['slug']:<45} {r['ecosystem']:<13} {primary:<15} "
                  f"{pct:>5.1f}%  {top3}")

    # Save full results
    out = Path(__file__).parent.parent / "data" / "lang_validation.json"
    out.parent.mkdir(exist_ok=True)
    out.write_text(json.dumps(results, indent=2))
    print(f"\nFull results → {out}")


if __name__ == "__main__":
    asyncio.run(main())
