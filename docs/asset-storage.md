# External asset storage

Generated artwork remains in Git. `external-assets.json` records exact acquired
bytes for build inputs, mostly photographs: identity, SHA-256, download URL, source page,
and its logical path used by the renderer. These are not all full-resolution upstream
originals: some are deliberately recorded historical download renditions. Replacing
one with a larger original is a reviewed image/content change, not a silent sync.
New original JPEGs use logical `.jpg` paths; no JPEG XL copy is created.
License and attribution records remain in `rights-inventory.json`.
When two guide paths use the same original, their matching source URL and
checksums identify one cache and backup object.

## Fetching originals

```sh
./scripts/asset_fetch.py --build-only
make
```

Fetch checks the local `assets/cache/sha256/` first, then the pinned public URL.
If that doesn't provide the exact bytes, it can fall back to the private backup
configured in `assets/setup/`. Private downloads may incur request and egress
charges. Use `--public-only` to exclude private storage. Every accepted file
must match the manifest SHA-256. The renderer also verifies decoded pixels.
Generated JPEG XL masters still come from Git.

Public fetches are paced at one request per second per provider (the Wikimedia
hosts share a limit). Transient failures get two retries after 10 and 60 seconds
with ±20% jitter, unless the server specifies a valid `Retry-After` of up to
five minutes. A longer wait or repeated throttling pauses that provider for the
rest of the run. Permanent HTTP errors and checksum mismatches are not retried.

## Encrypted Pages asset cache

Run the S3 wizard from a private terminal:

```sh
./scripts/asset_setup.py
```

The wizard checks the saved GitHub and AWS settings and offers to set up the
encrypted cache after GitHub access is configured. In the GitHub menu, choose
**Check or set up only the encrypted Pages cache** to skip OIDC changes. The
wizard uses the saved repository and can infer it from a GitHub `origin` on
first setup. Confirm the offered repository or enter it if discovery fails.

With an authenticated `gh` that can manage repository secrets, the wizard checks
for `SOSO_ASSET_CACHE_KEY` and offers to create it when missing. Without `gh` or
permission to list secrets through the CLI, it gives you the Actions settings URL.
Check whether the secret already exists. If it is absent, choose **New repository
secret**, type `generate` in the wizard, and paste the displayed key into GitHub as
`SOSO_ASSET_CACHE_KEY`. The key is 32 random bytes encoded as 64 hexadecimal digits.

To rotate the key intentionally with the CLI, run:

```sh
openssl rand -hex 32 | gh secret set SOSO_ASSET_CACHE_KEY --repo OWNER/REPO --app actions
```

Trusted Pages builds on `main` cache verified originals as authenticated
AES-256-GCM ciphertext.
The workflow decrypts into the temporary runner's build inputs and checks each
original against the manifest SHA-256. It saves only ciphertext to Actions.
A matching cache skips AWS authentication. Cache misses, evictions or rejected
objects use private S3 for the missing hashes. An older cache can still supply
matching originals after a manifest change. A new secret starts a fresh cache,
and when the secret is unset the workflow restores from S3 directly.

## GitHub access and asset sync

The Pages workflow uses GitHub OIDC to obtain short-lived AWS credentials. The
bucket, region and role ARN are repository variables. The role can read exact
keys and credentials are scoped to the download step. Private reads can incur
request and egress charges. Pull requests run source and interactive tests.

Populate the bucket with `make sync-assets`. To opt into verifying it
before pushing to `origin/main`, run from the repository root:

```sh
git config --local core.hooksPath .githooks
```

If you already use a custom hooks path, integrate `.githooks/pre-push` into your
existing hooks instead of replacing that setting. The check reads the manifest
from the commit being pushed, not from uncommitted files. For the dedicated S3
bucket, our single-part SSE-S3 uploads have an MD5 ETag. The hook compares listed
ETags and sizes with the manifest, then requests whole-object SHA-256 metadata
for exceptions or if listing is denied. Other providers use their usual metadata
checks. Verification never transfers image bodies; missing or unverifiable assets
block the push. Other branches
and remotes aren't affected. You can run `./scripts/asset_sync.py --verify` for
the current working-tree manifest at any time.

## Storage tool

The small tool lives in `scripts/asset_setup.py`, `scripts/asset_fetch.py`, `scripts/asset_sync.py`, and their
provider helpers. Boto3 handles S3, R2, and B2; native Google Cloud and Azure SDKs
handle GCS and Blob Storage. `uv` manages an isolated Python environment from
`pyproject.toml` and the committed `uv.lock`. The document-build container retains
its separate dependencies; cloud SDKs are not added to published documents or the
offline builder.
Run the service-first terminal wizard directly, or use one of its read-only modes:

```sh
./scripts/asset_setup.py            # Configure or resume
./scripts/asset_setup.py --dry-run  # Preview setup against current settings
./scripts/asset_setup.py --check-storage   # Check the saved storage configuration
./scripts/asset_setup.py --check-pages     # Check Pages for the repository at origin
```

Dry run follows the wizard’s preflight checks and reports what would change or
still needs verification. It does not update setup state, create resources, or
publish or dispatch workflows. Verify checks existing settings without configuring
anything or downloading objects. The two flags are mutually exclusive.

Choose AWS S3, Google Cloud Storage, Azure Blob Storage, Cloudflare R2, or
Backblaze B2, then supply the
bucket/container and optional path. Azure also needs the storage account. You can also run `uv run --locked scripts/asset_setup.py`.
The same command resumes setup. `assets/setup/storage-config.json` holds the
single selected provider and nonsecret settings. This default path is anchored to the repository,
not the terminal working directory. In an interactive terminal, saved text is prefilled and editable. Enter accepts
the field; delete its contents to clear a prefix and use the bucket root. Numbered
menus keep their displayed defaults. If interactive editing is unavailable, the prompt explicitly shows
the saved value: Enter keeps it and `-` clears a prefix. Choose another provider or edit a destination
to replace those defaults.

Successful initial destination checks are recorded. On a recognized rerun the
script rechecks provider-specific ownership/privacy/retention settings, but allows
existing assets rather than falsely requiring or claiming an empty path. A new
or changed destination still needs its initial empty-path check. No saved state
authorizes deletion, overwriting, or cloud permission changes.

Install `uv` once; it installs the locked SDK dependencies automatically. No manual
virtual environment activation or global Python package installation is needed.

After setup, back up verified local originals and check the backup:

```sh
make sync-assets
./scripts/asset_sync.py --verify
```

The Make target calls `./scripts/asset_sync.py` with no options. It uses the
saved storage configuration, does not delete anything, and is not part of
`make` or `make check`. Sync refuses to upload until the local cache has all manifest originals. It does
not fetch files. With a local S3 profile that permits listing, sync lists the
configured hash prefix, verifies matching single-part ETags and sizes from that
listing, and conditionally uploads missing originals. It prints each source
filename and size before transfer. Local verify uses the same listing to count
missing objects and check existing ones. If listing is denied, both modes
retain the exact-key behavior. Terminals show a
progress bar for local and remote checks. Redirected output and CI logs get
periodic counts and elapsed time. Use `--verbose` for per-asset details.
Verification uses metadata requests without downloading object bodies.

AWS uses the standard Boto3 credential chain, including `~/.aws/credentials` and named
profiles. If setup used a named profile, use the same `AWS_PROFILE` for sync
and verification. GCS uses Application Default Credentials; Azure uses token credentials,
not implicit account-key lookup. Native SDK dependencies are locked by `uv`.
No credentials belong in the manifest, setup state, cache, Docker image, or Git.

Uploads are create-only except B2's preserved-version appends. GCS generation-match
zero protects an existing live object, not a historical-only key. No sync removes
historical originals. Explicit deletion remains a separate, confirmed operation.

### Implementation and verification boundary

AWS setup retains its create/inspect wizard and IAM/OIDC plan. GCS and Azure setup
provide provider-specific guidance and read-only verification; their actual cloud
identity provisioning is not claimed to be automatic. Review the terminal output
before running its manual commands. No live GCS/Azure storage or federated CI tests
have been performed. Local tests mock provider SDK calls and check request construction,
conditional writes, verification failures, and deletion safeguards.

The optional metadata-verification GitHub workflow is **AWS-only**. Selecting another
service does not configure GitHub federation or switch the Pages workflow. GCS needs
Workload Identity Federation restricted to this repository and branch; Azure needs
an Entra federated identity with equivalent issuer/audience/subject constraints.
Use read-only CI permissions and a separate local upload identity. GCS's standard
Object Viewer role includes listing; a get-only custom role is needed to exclude it.
Azure's Blob Data Reader also permits listing; exact-key operation does not imply
that the assigned cloud role forbids listing. Narrow the container scope and review
ABAC if listing must be excluded. Never store service-account keys, storage-account
keys, or signed private URLs in repository configuration.

R2 and B2 use dedicated provider settings, not an arbitrary endpoint flag.
Conditional-write and identity guarantees are checked per service rather than
assumed from S3 API compatibility.

Provider references: [GCS copy/preconditions](https://docs.cloud.google.com/sdk/gcloud/reference/storage/cp),
[GCS federation](https://docs.cloud.google.com/iam/docs/workload-identity-federation-with-deployment-pipelines),
[Azure blob CLI](https://learn.microsoft.com/en-us/cli/azure/storage/blob),
[Azure login authorization](https://learn.microsoft.com/en-us/azure/storage/blobs/authorize-data-operations-cli).

## AWS bucket setup

Select **Amazon S3** in the wizard and enter the bucket name and optional
prefix. Reruns prefill the saved selection.

The wizard verifies your AWS account, then checks the bucket with an expected-owner
constraint before asking for a region. An accessible existing bucket supplies its
region automatically; setup immediately verifies its private settings and that
the selected path has no current objects, historical versions, or delete markers.
Denied or ambiguous responses do not establish that somebody else owns the bucket:
setup reports that it cannot verify access and offers another name or a clean stop.
The selected prefix is retained when changing the bucket name.

A generic `HeadBucket` 404 is not proof of absence: setup follows it with an
expected-owner `GetBucketLocation` request. Only an explicit `NoSuchBucket` error
leads to the new-bucket region prompt and
`create`/`skip` choice. Creation rechecks absence and requires separate exact
confirmation. Configuration is saved as `assets/setup/storage-config.json`; skipping
does not verify or create a bucket. Use `--check-storage` to inspect the saved bucket later.

GitHub access offers four numbered choices. Until access is configured, **1** is the default:

1. **Set up GitHub access.** Setup checks that GitHub CLI can write to the
   repository. For an empty repository, it asks before creating remote `main`
   with only the local license commit and uses GitHub's OIDC settings to verify
   the identity. For a fork or existing project, it uses a diagnostic workflow
   on `main` and waits for the exact run it started. The local branch and staged
   files stay unchanged.
   A generated diagnostic inherited from upstream can be refreshed for the fork.
   Custom workflow files are preserved. Pages skips branch creation and
   diagnostic-only pushes, and the wizard's exact diagnostic push can proceed
   before the originals have been uploaded. The diagnostic uses no AWS credentials
   and emits only its subject and audience; the script verifies and uses them without
   asking you to copy a token, inspect logs, or type the subject. If GitHub does not
   return the exact run ID or verification fails, setup stops instead of guessing or retrying dispatch.
   With a checked bucket, setup then compares the AWS role, OIDC provider and
   repository variables. If anything differs, it stops. If settings are missing,
   it asks once before creating them. The new role permits only reading the
   backup's hash-key objects from the trusted repository’s main branch, not just
   from one workflow. A new or changed identity gets its own role. Avoid concurrent IAM edits during setup. Static checks do
   not prove live access; no assets are downloaded.
   If reading a run was interrupted, rerun `./scripts/asset_setup.py`. The default
   resumes the exact run saved for the same repository and S3 destination, verifying
   it at its historical commit without dispatching again. Setup offers a fresh check only when the saved run is definitively unusable.
   If access, connectivity, or verification is uncertain, it keeps the saved run and stops.
2. **I already have the workflow identity (generate templates only).** After inspecting your successful
   trusted run, resume with the command below and choose this option. Supply only its exact OIDC
   subject (`sub`), never the token, to generate local IAM policy templates. The
   script validates its format but does not independently verify the supplied
   identity, apply IAM changes, or prove that access works.
3. **Skip GitHub access for now.** Save the bucket configuration without preparing
   a diagnostic or IAM policy templates. Existing access is not changed.
4. **Check or set up only the encrypted Pages cache.** Use the saved or detected
   repository to check or create the cache key without preparing an IAM plan.

### First setup in a new repository or fork

The wizard detects GitHub.com or GitLab.com from the checkout's fetch URL for
`origin`. The license-only push also verifies that the push URL selects that
same repository. At the end of setup, the wizard checks Pages for `origin`.
If GitHub Actions is unconfirmed, the wizard shows the Pages settings link
and asks you to select **GitHub Actions** under **Settings → Pages → Source**.
Answer `y` to recheck or press Enter to finish setup with Pages unconfirmed.
To rerun only the Pages check, use the standalone command.

```sh
./scripts/asset_setup.py --check-pages
```

This checks GitHub's Pages source or GitLab's Pages access and CI configuration
without changing repository settings. It exits successfully when the configured
source is confirmed, including before the first successful deployment. On
GitLab it also reports whether there is an active deployment if the account
has Maintainer or Owner access. Public configuration can be checked without
the forge CLI where the host allows anonymous API reads. For private projects
authenticate with `gh` or `glab`.

#### GitHub.com

1. Create an empty GitHub repository with no initial README, license, or
   `.gitignore`. Point the local checkout's `origin` at it. The source branch
   must start with a root commit containing only `LICENSE.md`. When starting
   from a source archive, commit `LICENSE.md` first and the other project files
   in a second local commit.
2. Run `./scripts/asset_setup.py` with the AWS profile for the asset bucket.
   Choose **Set up GitHub access** and confirm the license-only push when
   prompted. The wizard leaves remote `main` at that commit. You can rerun setup
   from the same checkout if interrupted after the license push.
3. Approve the AWS role, Actions variables, and encrypted cache key. Setup
   verifies the default immutable main-branch subject through GitHub's OIDC
   settings. The publishing workflow first exercises live AWS access after
   you push the project. If prompted, select **GitHub Actions** in
   **Settings → Pages** and answer `y` in the wizard to confirm the setting.
4. Upload the verified originals with `make sync-assets`. From your local `main`,
   run `git push -u origin main`. This fast-forwards the license commit to the
   project commit and triggers the Pages build with the configured variables.

For a fork, enable workflows in the fork's **Actions** tab and keep `main` as
its default branch. Point `origin` at the fork and run the same wizard, which
checks the fork's own workflow identity. If setup publishes a diagnostic commit,
fetch `origin/main` and integrate the commit before your next push.

To publish the current remote `main` without a new commit, run **Build and
publish SOSO** from the Actions tab or use `gh workflow run pages.yml --ref main`
after the publishing workflow is present on GitHub.

#### GitLab.com

1. Create a blank project and point `origin` at it. Use the license-first
   source history described above and enable Pages in project settings.
   Authenticate a current GitLab CLI with `glab auth login --hostname gitlab.com`
   using a Maintainer or Owner account with API write access.
2. Run `./scripts/asset_setup.py` for the S3 destination. Confirm the
   license-only push if the project is empty. GitLab's default branch must be
   protected `main` with the default CI ID-token subject. If GitLab does not
   protect it automatically, protect it in **Settings → Repository → Branch
   rules** and rerun setup.
3. Approve the AWS and GitLab configuration and the optional encrypted cache
   key. The role can read hash-key objects and trusts the verified project and
   namespace IDs on protected `main` for push and web pipelines.
   The wizard checks Pages settings at the end of setup. A license-only branch
   will show its Pages job as unverified until the project files are pushed.
4. Run `make sync-assets`, then manually push your local project `main`.
   The `publish-soso` job builds and publishes `build/site` using a
   GitLab.com hosted Linux runner with Docker-in-Docker. See the deployment in
   **Deploy → Pages**. GitLab.com limits the site and compressed artifact to 1 GB.

Use **Build → Pipelines → New pipeline** on `main` to publish without another
commit. The optional `verify-asset-backup` job in a web pipeline checks
object metadata and checksums. Merge request pipelines run source and interactive
tests without requesting private asset credentials.

Rerun the same command and press Enter to keep stored settings:

```sh
./scripts/asset_setup.py
```

The saved repository and workflow subject are offered as defaults. When those
settings exist, read-only checks compare GitHub repository variables and AWS
static role/policy settings. Results distinguish verified configuration from
unavailable or mismatched information. When both GitHub variables and AWS static
configuration match, the wizard goes directly to checking the cache key.
These checks never claim working GitHub access or object integrity, and do not
download objects.

Legacy and immutable-ID branch/environment subjects are accepted by explicit
planning; repository IDs alone never establish which format GitHub emits.
The diagnostic matches the current backup job: `main` without an environment.
For environment-scoped jobs, both jobs must use the same protected environment
and its deployment-branch restrictions; customized subjects require separate
review and are not synthesized by this tool.

Bucket-only setup leaves existing IAM plans unchanged. Re-running does not revoke
any previously configured access. No IAM policies are generated from a guessed
identity; live federation and service-checksum verification remain separate checks.

### AWS OIDC setup without GitHub CLI

Run the same wizard and choose **Set up GitHub access**.

```sh
./scripts/asset_setup.py
```

For a new public repository, the wizard can confirm and push the license commit
using Git, then check the public OIDC settings and generate the IAM templates.
For an empty private repository, authenticate with `gh` so setup can read its
OIDC settings before configuring access.

For an existing repository with no saved workflow subject, the wizard generates
a diagnostic and offers to publish it using Git. Run **Inspect asset identity** on `main` from
the Actions tab. Paste the `sub` reported by the successful run into
the wizard prompt to generate the IAM templates. Press Enter if you need to finish
in a later session. The saved repository remains the default when you rerun setup. The
wizard prints the AWS commands that use those templates and the three repository
variable names and values. Set those variables under **Settings → Secrets and
variables → Actions → Variables**. Then run **Verify private asset metadata** from
the Actions tab to check the configured role against the uploaded originals.

### Bucket creation and checks

Choose **create** in the wizard to create a missing bucket. The wizard checks
absence and asks for confirmation after showing the account, region, security
settings and cost implications. It disables ACLs, blocks public access and uses
SSE-S3 encryption. Versioning is off by default; without it, deleted originals
cannot be recovered through S3 versions. Keep an independent backup. A partial
failure stops without rolling back or deleting the bucket.

For an existing bucket, setup verifies ownership, region, public-access blocks,
ACL-disabled ownership and encryption. A new destination must be empty of both
current objects and historical versions and delete markers. A recognized rerun
can reuse a populated destination. Versioning is inspected, not altered.
Enabled lifecycle expiration rules stop setup for review. Use
`asset_sync.py --verify` separately to check object checksum metadata.
The bucket checks cover configuration. A review of cross-account access
through bucket policies and access points is separate.

The setup identity needs read permissions including `s3:ListBucket`,
`s3:ListBucketVersions`, and the bucket-configuration reads. The CI role still
needs **only GetObject**, not LIST. Denied, incomplete or unexpected responses stop
the check. An empty-path result is point-in-time, not a namespace lock; conditional
hash-key uploads still prevent overwrites. Public-access blocking does not prove
absence of private cross-account bucket/access-point grants, which need separate
review.

## Integrity verification

Every object key is derived from the original's SHA-256. Uploads first compute local
SHA-256, MD5, SHA-1, CRC32C and size. Verification compares provider-backed checksum
metadata and size with those expected values; arbitrary user metadata is not accepted
as integrity evidence. Missing or unsupported checksums fail as **UNVERIFIED** rather
than causing an implicit download.

- **S3:** single-part uploads send SHA-256 and Content-MD5. Sync and local
  verification accept matching size and single-part MD5 ETags from LIST for the
  dedicated SSE-S3 backup. If the listing is unavailable or inconclusive,
  per-object HEAD checks compare full-object SHA-256 and size where available.
  HEAD can also verify an eligible unencrypted/SSE-S3 MD5 ETag. Composite
  checksums and unsupported encryption cases are rejected.
- **R2:** single-part uploads send Content-MD5; verification compares the documented
  single-part MD5 ETag and size. Multipart ETags are not whole-object checksums.
- **GCS:** uploads provide MD5/CRC32C with generation-match zero. Native metadata
  checks compare CRC32C, optional MD5 and size. SDK automatic checksum-failure
  deletion is disabled; an error never authorizes cleanup or overwrite.
- **Azure:** uploads are forced to one PUT (maximum 256 MiB) with Content-MD5.
  Verification compares the stored content MD5 and size against the manifest,
  without requiring a machine-local upload receipt. This assumes a dedicated
  location written by this workflow: Azure permits the MD5 property to be changed
  separately, so this is not protection against an independent writer changing
  both data and metadata. Missing or mismatched checksums still fail; verification
  never authorizes overwriting unexpected content. The local verification report
  is informational, not required for verification on another machine.
- **B2:** HEAD supplies the current version identifier; native `get_file_info`
  confirms the exact bucket, filename and file ID, then compares the service's
  whole-file SHA-1 or MD5 and size. Values such as `none`/unverified hashes are
  rejected. The native metadata check uses a bucket-bound application key with
  `readFiles`; it does not require LIST. See provider credentials below.

These checks avoid asset-body downloads and associated transfer costs. Metadata
requests can still have charges. They are **not** a byte-for-byte restore test,
cryptographic proof beyond the provider checksum used, or proof that the full build
can be recovered using the private backup. A denied metadata request remains a
failure; without listing permission, an S3 403 cannot reliably distinguish a missing
object from inaccessible data.

Local cache validation still hashes actual bytes with SHA-256. Retrieved public
sources and private fallback objects must match that hash before
atomic installation at `assets/cache/sha256/ab/<full-sha256>`. Changed sources fail
rather than silently substituting images. Default sync never deletes anything.
A private backup is not a redistribution license.

## Optional GitHub verification

`Verify private asset metadata` (`verify-asset-backup.yml`) is manual-only,
AWS-only and restricted to trusted `main`, without a pull-request trigger or
publication. It obtains short-lived OIDC credentials for the metadata-check step,
then runs:

```sh
uv run --locked python -m soso.assets.asset_sync_ci
```

The workflow uses manifest keys directly, never lists the bucket, and does not
read the local setup. It verifies object metadata independently of the public
image hosts. It does
not download files, build guides, use the Actions cache, or publish the site.

## Optional deletion

To audit generated web assets and cached originals from the repository root:

```sh
python3 build-container/audit_web_assets.py build/site
./scripts/asset_sync.py --audit-cache
```

The web audit reports exported images and fonts with no static reference in the reader files. It excludes the generated inventories so a file cannot count as used just because it was packed. Review reported files for dynamic references before removing their export. PDFs embed their images, so the web audit does not establish which original produced an embedded image.

For the project's dedicated S3 asset prefix, preview a batch after publishing:

```sh
./scripts/asset_sync.py --prune-unused
./scripts/asset_sync.py --prune-unused --apply
```

The preview lists exact content-addressed objects outside the working and staged manifests and the manifest history in the full local checkout. It also reads the working manifests in linked worktrees. Fetch retained remote branches and tags before use so their history is represented locally. The maintenance identity needs to list the asset prefix. With `--apply`, the tool keeps objects without verified local originals and asks for confirmation once for the rest. It rechecks retention and the local copies before sending any deletes.

To remove an individually reviewed historical object:

```sh
./scripts/asset_sync.py --delete <full-hash>
```

Repeat `--delete` for exact keys;
the tool does not list the bucket. Currently referenced objects cannot be deleted.
The warning explains that historical rebuilds can break and requires typed terminal
confirmation. There is no unattended bypass. No local files or historical object
versions are purged. Use a separate narrowly scoped maintenance identity, not the
CI reader or normal uploader.

## Cloudflare R2 and Backblaze B2

The setup wizard provides an unverified plan and limited endpoint/live-prefix
checks for these providers. It does not prove privacy, effective permissions or
historical emptiness, and does not create buckets or configure GitHub credentials.
Remaining manual checks are stated explicitly. Native endpoints are constrained;
ambient AWS credentials are never sent to these services.

Supply dedicated credentials through your local secret management:

- R2: `SOSO_R2_ACCOUNT_ID`, `SOSO_R2_ACCESS_KEY_ID`,
  `SOSO_R2_SECRET_ACCESS_KEY`.
- B2: `SOSO_B2_REGION`, `SOSO_B2_ACCESS_KEY_ID`,
  `SOSO_B2_SECRET_ACCESS_KEY` (application-key ID and key).

B2 metadata verification additionally requires the application key to be bound to
the intended bucket with `readFiles`; the tool validates its allowed bucket/prefix
and the returned file identity. Uploaders also require `writeFiles` and
`readBucketLifecycleRules`. Do not grant `deleteFiles` or lifecycle-write permission
to normal backup identities. R2 tokens may include broader LIST/delete permissions
than the AWS exact-key role; review them rather than claiming equivalent scope.
Disable R2 public access and avoid lifecycle expiry for both services.

**B2 appends versions, not conditional creation.** A matching existing object is
verified through metadata without an upload. An authenticated current-key absence
permits an append; a checksum mismatch or denied access stops. Before writing, sync
rejects lifecycle expiration or uninspectable retention settings. A new upload must
return a valid version ID; metadata checks verify both that version and the current
object. No object bodies are downloaded. Concurrent correct writers may append
identical versions, costing storage. Upload retries are disabled; an ambiguous
response may leave an unacknowledged version for the next explicit run to inspect.
Failures do not trigger deletion or history cleanup. Administrators must preserve
retention settings and limit deletion permissions.

Confirmed B2 prune hides the current key with a delete marker; it does not reclaim
historical-version storage. Version-specific deletion and automatic historical
recovery are not implemented. No live R2/B2 validation has been performed; tests
use synthetic SDK/native API responses.

## Research originals (not Pages inputs)

Keep exact source PDFs, test packets, data files and other research references
in the same local checksum cache as images, without adding them to
`manifests/external-assets.json`. Link arXiv paper citations to the abstract
page and archive the exact versioned PDF separately. If an older citation
did not specify a version, distinguish the version captured from the version
originally consulted. Keep direct HTML links when they identify a specific
figure or section.

For an HTML source that depends on media, capture and test the page together
with the figures, audio, or other media the guide relies on. For curated static readings, store one self-contained HTML
file with the necessary figures embedded. It opens offline in the local
asset library with no viewer or separate copies of the figures. Only add a public archive
link for a verified snapshot of the cited source, not for a different file
or an archived copy of a SOSO guide.

If the archived file is a derived capture rather than the response at its
source URL, add the trusted recipe ID to the citation's `archive_recipe`
field and register the derived file with `--source-url URL --recipe ID`.
During recovery a recipe runs only after the cached and original local copies
are unavailable. Recipes are versioned code in SOSO, not commands from a
citation. If the new result differs, recovery reports the mismatch rather
than changing the checksum; an explicitly approved private backup can still
supply the original bytes. The NASA Doppler pilot archives the main lesson and
five credited science graphics, not the publisher’s navigation or optional
third-party song.

Register a file you have permission to retain:

```sh
./scripts/asset_sync.py --archive path/to/source.pdf --source-url https://publisher.example/source.pdf
```

Add `--backup-approved` to the same command only after confirming that this exact
copy may be backed up to your private provider. That flag does not upload. If a
document must stay on your machine, leave it off. In particular, do not mark
restricted rules manuals, private communications, or unclear-rights material
approved merely because you have a copy. Pass multiple files without
`--source-url` for local-only ingestion when you do not have individual URLs
ready; re-archive with the original URL to record provenance.

```sh
./scripts/asset_sync.py --research           # Explicit private backup of approved originals
./scripts/asset_sync.py --research --verify  # Check stored metadata without downloading
./scripts/asset_sync.py --restore-research SHA256
```

Research backups use `research/sha256/…` below the configured storage prefix.
The ordinary GitHub role and release-prune command only use the sibling
`sha256/…` prefix. This boundary assumes the provider credentials are scoped
accordingly; the commands do not change permissions. If your local operator
uses a restricted profile, give that profile the existing backup permissions on
the research prefix, not the GitHub role. Research backup uses the same 256 MiB
single-request limit as image backup; larger files can still be archived locally.
Even when the same bytes
are registered twice, the local cache holds them once. Neither ordinary
`make sync-assets` nor the Pages workflow touches the research archive.
The local build stages only the checksums in the build manifest, not every
file in the shared cache.
For bulk recovery from a local checkout, run `./scripts/asset_fetch.py`.
Without `--build-only`, it restores both build inputs and any entries in the
private research catalog. A fresh checkout without that catalog restores build
inputs only; copy the catalog from your private backup to recover its inventory.
For each research entry, the command checks the cache, tries the catalogued
local paths and public URLs, then tries the configured research backup only for
entries approved for it. `--public-only` disables private storage reads for both
collections. Each file must match the catalogued SHA-256. Unrecoverable files
are reported by original name; successful recoveries stay cached. The catalog,
original paths, and remote storage are not modified. GitHub Pages remains
build-only.

A normal local fetch also refreshes `private-resources/asset-library/index.html`,
including after a partial fetch. Run `./scripts/asset_fetch.py --index-only` to
refresh it without contacting a source. The index searches names, titles, and
notes and filters by event, source, type, collection, and cache status. Links
use original-name hard links to the cache on the same filesystem. They share
file contents, so save edits under a different path. Status
reflects local presence and expected size at generation time; it is not another
checksum verification. The index and links are ignored, and build-only and CI
fetches never generate them.

The single-file restore uses the exact SHA-256 and prints the verified cache path.
Keep a separate private backup of `assets/research-catalog.json` if you need to
recover original filenames and links after losing the checkout; the catalog is
Git-ignored and is not uploaded by these commands. This does not move or delete
the original files in `private-resources/`.

In the local research catalog, optional `library` metadata records a short
`title`, event IDs in `events`, a `publisher_page`, or a known `origin` for
a local-only item that has no publisher link. A `publisher_page` helps readers
find the source; it is not a claim that the URL returns the original bytes.
Keep division-wide manuals grouped by division. Do not substitute a guessed
download for an unverified source.

For the first private capture of references that declare an `archive_recipe`,
run `./scripts/asset_fetch.py --capture-readings`. It skips already catalogued
recipes. Use the normal fetch command to recover a missing known snapshot;
recovery accepts only the catalogued checksum. An updated publisher page is
not a replacement for the old snapshot. Direct PDFs and other downloadable
files still use their original bytes. Review each recipe's text boundaries and
media rights before adding it to a citation. This command is local only and
does not upload files or add them to the Pages manifest.

## Website asset library

Open `build/site/index.html` as a local file and choose **Asset Library**.
A title opens the named local hard link when the original is present.
Local availability is a snapshot. The file links use absolute paths, so
refresh them after moving the checkout. Browsers can block local file links
from a page served over HTTP. Open the local copy directly for that use.

```sh
./scripts/soso assets library
./scripts/soso assets library --public
./scripts/soso verify --root build/public --public --links
```

The first command stages an updated local library and checks the site
before replacement. The second builds a separate preview under
`build/public/site/`. It needs room for another copy of the site.
The catalog and relevant event pages link to the library. A link from
an event selects that event. Both versions share search, sorting and filters.

GitHub and GitLab Pages use the public mode. Build entries come from
the tracked external asset and rights inventories. Research entries are
an explicit selection in `manifests/public-research.json`. Use only links
suitable for public distribution and descriptions cleared for publication.
The entry fields are title, events, type, license, url, page and archive.
Private notes, local paths, storage details and availability stay out of
the public index. A resource title prefers its direct HTTPS URL, then its
publisher page, then an archive. Some publishers impose access conditions.
An entry is a link and does not grant redistribution rights.

Ordinary verification works offline. `./scripts/soso assets verify-links`
sends HEAD requests to the listed publishers. Review failures individually,
since some publishers reject automated requests. This check is optional.

## Generated products and local cleanup

`manifests/generated-assets.json` records approved workshop exports and
Engineering CAD practice files. Each product has a stable path-based ID,
a SHA-256 address and service checksums. The local byte store is
`assets/cache/sha256/<first-two-hex-digits>/<sha256>`. The builder stages verified objects from this cache before checking inputs.
Editable models, fit definitions, checksums and the approved inventory stay
in Git. Restoring a new checkout needs access to the configured backup for
generated objects that have no public source.

```sh
./scripts/soso assets fetch
./scripts/soso assets sync --generated
./scripts/soso assets verify --generated
```

Fetch verifies every product by size and SHA-256. A configured private
backup can supply missing objects. Public-only mode skips private storage
and fails if a required generated product is absent. Syncing
generated products is a separate upload selection. It reads the approved
inventory only. A workshop trial writes a candidate inventory beside its
review reports and places its generated bytes in the cache. Candidate bytes
do not become approved or eligible for upload by being cached.

`make clean` removes the local website along with other build products.
`make clean-assets DRY_RUN=1` previews the separate cache eviction and
`make clean-assets` performs it. Back up local-only items before eviction.
Keep storage settings, research catalogs and independent review evidence
outside the cache. After a restore, rebuild the local site or refresh its
library. Run `./scripts/soso verify --local-assets` on the host to validate
the private links. Online availability checks are opt-in and have a separate
cache under `assets/cache/`.

### Selecting and recovering objects

The following commands preview recovery coverage, fetch one edition with
its source dependencies and workshop parts, or fetch all approved exports.

~~~sh
./scripts/soso assets recovery
./scripts/soso assets fetch --event engineering-cad-c --year 2027
./scripts/soso assets fetch --generated
./scripts/soso assets fetch --research
./scripts/soso assets gc
~~~

The recovery report distinguishes past backup evidence from a fresh
verification. An online URL can expire. Use the corresponding verify command
before eviction. The report labels unknown objects separately. Trial
receipts and backup evidence survive cache eviction under the ignored
assets/receipts directory. Garbage collection lists only unlinked objects
from expired workshop trials after checking active manifests, other
worktrees, Git history, private research and other live trial receipts.
Passing --apply performs that local deletion. It never deletes online objects.

### Reading selections

A reading may have several files. A URL may also represent several readings.
Each local copy has its own identifier and carries its approved resource ID
separately. The ignored assets/public-selections.json links approved public
fields to exact local representations. On first use it can be initialized
from the existing approved catalog with ./scripts/soso assets project --write.
Review the fields and copy IDs there. Run ./scripts/soso assets project
to check the projection, or repeat with --write to regenerate the tracked
manifest. Inspect the resulting diff. Publication reads only the tracked
public manifest and rejects unexpected fields and private locations.

## Local recovery checks

The pre-push check reads both asset manifests from the outgoing commit.
It checks each distinct object once, including generated files. Local
verification checks both the identity and contents of a cache alias.

Use `./scripts/soso assets fetch --research --event thermodynamics-b --year 2027`
to restrict recovery to readings assigned to an edition. A source address or
a rebuild recipe is a possible recovery route. Only independently checked
backup evidence qualifies as a verified backup. Use
`./scripts/soso assets recovery` to see the breakdown before any eviction.

Private selections identify a copy by its content and copy identifier.
A projection write also migrates legacy filename-based selections after
validating them. Keep the private selection file out of Git. The public
projection contains only the approved fields.

`./scripts/soso assets aliases` previews obsolete generated hard links.
Add `--apply` to remove only recorded aliases that still have another link.
Unknown files and the last surviving copy are protected. The cache and
independent reviewer notes have separate lifecycles.

After an interrupted workshop approval, use
`./scripts/soso assets promote --recover`. Recovery checks the saved and
current hashes, restores uncommitted changes, and preserves completed
approvals. An unexpected edit stops recovery for inspection.

## Selection and recovery evidence

Publication resolves the requested years before restoring the encrypted
cache or fetching objects. Include every use of a shared object when
deciding if it belongs to an edition. Transfer its bytes once. The
pre-push check still covers every outgoing manifest reference.

`./scripts/soso assets project` validates public selections locally.
`--write` updates the private selections and tracked public fields together.
After an interruption, use `./scripts/soso assets project --recover` to
restore the prior pair. Recovery stops if it detects an unrelated change.
Private copy identities, availability, cache paths, and verification
receipts stay out of the public HTML.

`./scripts/soso assets recovery --json` lists each object's uses and
available recovery evidence. New verification receipts identify the
provider, account or endpoint binding, bucket, prefix, checksum, service
version when available, and UTC verification time. A receipt for a different
destination or one missing provenance is historical evidence. Only an
actual service check can confirm the current contents of remote storage.
Listing recovery evidence performs no network transfers.
