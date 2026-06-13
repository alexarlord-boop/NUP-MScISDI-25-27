"""
Pilot sample: 25 hand-picked repositories with strong priors on performance tier.
Used for MVP pipeline validation — sanity-check that computed scores rank these
repos in the expected order before scaling to N=300.
"""

PILOT_REPOS = [
    # --- Sánchez Ruiz et al. (2023) anchors: published proxy values available for validation ---
    # Expected ranking from paper: vscode ≈ angular > kubernetes > tensorflow (on adapted DF/LT)
    "microsoft/vscode",              # TypeScript; highest DF in paper, tight review cycle
    "angular/angular",               # TypeScript; regular releases, structured reviews
    "kubernetes/kubernetes",         # Go; high volume, moderate LT due to scale
    "tensorflow/tensorflow",         # Python/C++; slower OSS release cadence

    # --- Expected Elite: fast cadence, tight reviews ---
    "astral-sh/ruff",                # Rust/Python; weekly releases, CI-heavy
    "etcd-io/etcd",                  # Go; CNCF project, GitHub-native, structured releases
    "denoland/deno",                 # TypeScript/Rust; regular minor releases
    "rust-lang/cargo",               # Rust; structured, well-governed

    # --- Expected High: active but not hyperscale ---
    "tiangolo/fastapi",              # Python; active, responsive maintainer
    "tokio-rs/tokio",                # Rust; good release discipline
    "grpc/grpc-go",                  # Go; enterprise-grade review culture
    "vercel/next.js",                # TypeScript; very high PR volume

    # --- Expected Medium: active but looser release discipline ---
    "pallets/flask",                 # Python; stable, conservative cadence
    "gin-gonic/gin",                 # Go; moderate activity
    "spring-projects/spring-boot",   # Java; traditional cadence, slow PRs
    "actix/actix-web",               # Rust; moderate, community-driven
    "django/django",                 # Python; conservative, LTS-oriented

    # --- Expected Low: slow/irregular release cadence ---
    "psf/requests",                  # Python; maintenance mode, rare releases
    "celery/celery",                 # Python; irregular releases
    "scrapy/scrapy",                 # Python; slow, infrequent releases
    "apache/kafka",                  # Java/Scala; heavy formal process, slow PRs
    "hashicorp/terraform",           # Go; large enterprise cadence, long PR cycles

    # --- Diverse / stress-test ---
    "neovim/neovim",                 # C; community-driven outlier
    "moby/moby",                     # Go; Docker engine, large project
    "helm/helm",                     # Go; CNCF formal release governance
]
