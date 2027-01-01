#!/usr/bin/env python3
"""Pattern scanner for the audit skill. Reads files and git metadata only: no network, no writes.

Usage: python3 scan.py <root> [--platform auto] [--paths DIR ...] [--max N]
  --platform  auto (default), or a comma list of mobile, web, backend
  --paths     scan only these folders or files, relative to <root>
Results are candidates to check by hand, not findings. Secret values are never printed.
"""
import argparse, base64, json, os, re, subprocess

SKIP_DIRS = {".git", "node_modules", "build", "dist", "Pods", ".dart_tool", ".gradle", "vendor", ".next",
             ".expo", "DerivedData", "venv", ".venv", "__pycache__", "coverage", ".claude", ".idea", "target"}
EXTS = {".js", ".jsx", ".ts", ".tsx", ".mjs", ".cjs", ".dart", ".kt", ".kts", ".java", ".swift", ".m", ".mm",
        ".gradle", ".xml", ".plist", ".json", ".yaml", ".yml", ".toml", ".properties", ".py", ".php", ".go", ".rb",
        ".cs", ".rs", ".sql", ".rules", ".html", ".vue", ".svelte", ".astro", ".prisma", ".graphql", ".sh", ".tf",
        ".ini", ".cfg", ".conf"}
LOCKS = {"package-lock.json", "yarn.lock", "pnpm-lock.yaml", "bun.lock", "composer.lock", "pubspec.lock", "go.sum"}
MAX_BYTES = 1_500_000
SENSITIVE = re.compile(r"(^|/)(\.env(\.(?!example|sample|template)[\w.-]+)?|[^/]+\.(jks|keystore|p8|p12|pem)|"
                       r"key\.properties|[^/]*service[-_]?account[^/]*\.json)$", re.I)
# Tests, fixtures, docs, and API collections: hits there are counted, not listed
NON_APP = re.compile(r"(^|/)(__tests__|__mocks__|tests?|e2e|integration_test|fixtures|mocks?|test-utils|docs?|"
                     r"examples?|samples?|postman|stories)/|[._-](test|spec|e2e-spec|stories)\.\w+$|_test\.\w+$|"
                     r"\.postman_collection\.json$", re.I)

MOBILE_DEPS = {"expo", "react-native", "@capacitor/core", "@ionic/angular", "@ionic/react", "nativescript"}
WEB_DEPS = {"next", "vite", "react-dom", "vue", "nuxt", "@angular/core", "svelte", "@sveltejs/kit", "astro",
            "@remix-run/react", "gatsby"}
SERVER_DEPS = {"express", "fastify", "@nestjs/core", "koa", "hono", "@hapi/hapi", "firebase-admin",
               "firebase-functions", "@supabase/supabase-js", "prisma", "@prisma/client", "sequelize", "typeorm",
               "mongoose", "drizzle-orm"}

# (level, name, regex, listed even in tests and docs)
SECRETS = [
    ("P0", "Private key", r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----", True),
    ("P0", "Key rahasia pembayaran (live)", r"\b[sr]k_live_[A-Za-z0-9]{10,}", True),
    ("P3", "Key rahasia pembayaran (test)", r"\b[sr]k_test_[A-Za-z0-9]{10,}", False),
    ("P0", "Key server Midtrans/Xendit", r"\b(?:Mid-server-[\w-]{8,}|xnd_production_\w{8,})", True),
    ("P0", "Key vendor AI", r"\bsk-(?:ant-|proj-)?[A-Za-z0-9_-]{20,}", True),
    ("P0", "Secret key Supabase", r"\bsb_secret_[\w-]{10,}", True),
    ("P0", "Kredensial AWS", r"\bAKIA[0-9A-Z]{16}\b", True),
    ("P0", "Token GitHub/Slack", r"\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_\w{30,}|xox[baprs]-[\w-]{10,})", True),
    ("P0", "URL database berisi password", r"\b(?:postgres(?:ql)?|mysql|mongodb(?:\+srv)?|redis)://[^\s:/@\"'$<{]*:[^\s@\"'$<{]+@", True),
    ("P3", "Key Google (cek pembatasannya)", r"\bAIza[0-9A-Za-z_-]{35}", False),
    ("P2", "Password/secret ditulis langsung", r"(?i)\b\w*(?:password|passwd|client_?secret|api_?secret|jwt_?secret|secret_?key)[\"']?\s*[:=]\s*[\"'][^\"'\s${}]{8,}[\"']", False),
]
JWT = re.compile(r"\beyJ[\w-]{10,}\.(eyJ[\w-]{10,})\.[\w-]{10,}")

# (level, platforms, name, regex). Platforms: m mobile, w web, b backend, c any client (m or w), * all
RULES = [
    # Any client
    ("P0", "c", "Nama env publik terlihat seperti secret", r"\b(?:EXPO_PUBLIC|NEXT_PUBLIC|VITE|REACT_APP|NUXT_PUBLIC)_\w*(?:SECRET|SERVICE_ROLE|PRIVATE|OPENAI|ANTHROPIC|GEMINI)\w*"),
    ("P0", "c", "App memanggil vendor AI langsung", r"api\.openai\.com|api\.anthropic\.com|generativelanguage\.googleapis\.com|dangerouslyAllowBrowser"),
    ("P1", "c", "Token di storage tanpa enkripsi", r"(?i)(?:AsyncStorage\.setItem|localStorage\.setItem|sessionStorage\.setItem|prefs?\w*\.setString|preferences\w*\.setString|\.putString|UserDefaults\.standard\.set)\s*\([^\n]*(?:token|jwt|session|password|credential)"),
    ("P1", "c", "Client mungkin menentukan role/status berbayar", r"(?i)(?:\.update|\.upsert|\.insert|updateDoc|setDoc)\s*\([^)]{0,200}\b(?:role|is_?admin|is_?premium|is_?pro|balance|credits)\b"),
    ("P1", "c", "Foto stok atau dummy dari internet", r"images\.unsplash\.com|picsum\.photos|placehold\.co|via\.placeholder\.com|randomuser\.me|pravatar\.cc"),
    ("P2", "c", "Retry tanpa cek status (4xx dan 429 ikut diulang)", r"\bretry\s*:\s*(?:true|[1-9])\b"),
    ("P2", "c", "Loop halaman (cek batas maksimum)", r"while\s*\([^)\n]*(?:has_?more|hasNext|next_?page|nextCursor|cursor)"),
    ("P2", "c", "Kode voucher ditulis langsung", r"(?i)(?:voucher|coupon|promo)_?code\w*[\"']?\s*[:=]\s*[\"'`][A-Z0-9]{4,}[\"'`]"),
    ("P3", "c", "Format harga manual", r"[\"'`]Rp\.?\s*[\"'`]\s*\+|`Rp\.?\s*\$\{|[\"'`]IDR\s*[\"'`]\s*\+"),
    ("P3", "c", "Tanggal promo atau kedaluwarsa ditulis langsung", r"(?i)(?:berlaku|valid|expires?|hingga|until)[^\n\"'`]{0,20}\d{1,2}\s+(?:jan|feb|mar|apr|mei|may|jun|jul|agu|aug|sep|okt|oct|nov|des|dec)\w*\s+20\d\d"),
    ("P4", "c", "Timer/listener (cek dilepas atau tidak)", r"\bsetInterval\(|\.addListener\(|Timer\.periodic|\.listen\("),
    # Mobile
    ("P1", "m", "HTTP/TLS dilonggarkan", r"usesCleartextTraffic\s*=\s*\"true\"|\"usesCleartextTraffic\"\s*:\s*true|cleartextTrafficPermitted\s*=\s*\"true\"|NSAllowsArbitraryLoads|badCertificateCallback|ALLOW_ALL_HOSTNAME|X509TrustManager"),
    ("P1", "m", "Release mungkin memakai signing debug", r"signingConfig\s*=?\s*signingConfigs\.(?:debug\b|getByName\(\"debug\"\))"),
    ("P2", "m", "SDK auth memakai AsyncStorage", r"storage:\s*AsyncStorage|getReactNativePersistence"),
    ("P2", "m", "WebView dan bridge", r"addJavascriptInterface|setJavaScriptEnabled|JavaScriptMode\.unrestricted|originWhitelist|addJavaScriptChannel|injectedJavaScript|WKScriptMessageHandler"),
    ("P2", "m", "Component Android exported", r"android:exported\s*=\s*\"true\""),
    ("P2", "m", "Permission sensitif", r"(?:READ_SMS|RECEIVE_SMS|READ_CONTACTS|READ_CALL_LOG|ACCESS_BACKGROUND_LOCATION|MANAGE_EXTERNAL_STORAGE|QUERY_ALL_PACKAGES|SYSTEM_ALERT_WINDOW|READ_MEDIA_IMAGES|READ_MEDIA_VIDEO)\b"),
    ("P2", "m", "Deep link (cek validasinya)", r"Linking\.(?:addEventListener|getInitialURL)|useURL\(|uriLinkStream|getInitialLink|onOpenURL|android:scheme="),
    ("P2", "m", "List tanpa virtualisasi", r"<ScrollView\b[^>]*>(?:(?!</ScrollView>)[\s\S]){0,600}?\.map\(|ListView\(\s*(?:\w+:\s*[^,\n]+,\s*)*children:"),
    ("P3", "m", "Backup Android aktif", r"android:allowBackup\s*=\s*\"true\"|\"allowBackup\"\s*:\s*true"),
    # Web
    ("P1", "w", "HTML mentah dirender (XSS)", r"dangerouslySetInnerHTML|v-html=|\.innerHTML\s*=|\{@html\s"),
    ("P2", "w", "Redirect dari parameter URL (open redirect)", r"(?:router\.push|redirect|location\.href\s*=|window\.location\s*=)\s*\(?\s*(?:searchParams|query|params|req\.query)\b"),
    ("P2", "w", "Source map ikut dipublikasikan", r"productionBrowserSourceMaps\s*:\s*true|\bsourcemap\s*:\s*true"),
    # Backend
    ("P0", "b", "RLS dimatikan", r"(?i)disable\s+row\s+level\s+security"),
    ("P0", "b", "Policy RLS terbuka", r"(?i)(?:using|with\s+check)\s*\(\s*\(?\s*true\s*\)?\s*\)"),
    ("P1", "b", "Policy hanya cek sudah login", r"(?i)(?:using|with\s+check)\s*\(\s*(?:auth\.uid\(\)\s+is\s+not\s+null|auth\.role\(\)\s*=\s*'authenticated')\s*\)"),
    ("P1", "b", "SECURITY DEFINER (cek auth dan search_path)", r"(?i)security\s+definer"),
    ("P0", "b", "Hak akses dari user_metadata", r"(?i)(?:raw_)?user_metadata[^\n]{0,60}(?:role|admin)"),
    ("P0", "b", "Firebase rules terbuka", r"allow\s+[\w,\s]+(?::\s*if\s+true\s*)?;|\"\.(?:read|write)\"\s*:\s*(?:true|\"true\")"),
    ("P1", "b", "Firebase rules hanya cek login", r"allow\s+[\w,\s]+:\s*if\s+request\.auth\s*!=\s*null\s*;"),
    ("P2", "b", "service_role (cek hak akses manual)", r"(?i)service_role"),
    ("P0", "b", "JWT tidak diverifikasi", r"\bjwt\.decode\(|\bjwtDecode\(|verify_signature[\"']?\s*:\s*False|ignoreExpiration\s*:\s*true|algorithms?\s*[:=]\s*\[?\s*[\"']none[\"']|verify_jwt\s*=\s*false"),
    ("P0", "b", "SQL dari gabungan string", r"(?i)(?:\b(?:query|execute|raw|unsafe)|\$(?:query|execute)RawUnsafe)\s*\(\s*(?:f[\"']|`[^`]*\$\{|[\"'][^\"'\n]*[\"']\s*(?:\+|%|\.\s*\$))|f[\"']{1,3}\s*(?:select|insert|update|delete)\b[^\n]*\{"),
    ("P0", "*", "Eksekusi perintah/kode", r"\beval\(|child_process|\bexecSync\(|os\.system\(|shell\s*=\s*True|\bshell_exec\("),
    ("P1", "b", "Body langsung masuk database", r"(?:create|update|insert|upsert|findByIdAndUpdate|assign|updateOne|insertOne)\w*\s*\([^;]{0,160}(?:\.\.\.\s*(?:req\.body|body|request\.body)\b|\breq\.body\s*[,)}]|\$request->all\(\)|request\.data\s*[,)])|\$guarded\s*=\s*\[\s*\]|fields\s*=\s*[\"']__all__[\"']"),
    ("P1", "b", "Nominal/role dari request", r"(?i)(?:req\.body|request\.(?:data|json|form)|\bbody)(?:\.|\[[\"']|\.get\([\"'])(?:price|amount|total|role|is_?admin|user_?id|balance)\b"),
    ("P2", "b", "Query dengan ID dari request (cek pemilik)", r"(?:params|query|body)\.(?:\w*[iI]d)\b|findById\(|request\.(?:args|query_params)\.get\([\"']\w*id"),
    ("P1", "b", "Hash lemah", r"(?i)createHash\(\s*[\"'](?:md5|sha1)[\"']|hashlib\.(?:md5|sha1)\(|\bmd5\("),
    ("P2", "b", "Random tidak aman (bahaya untuk OTP/token)", r"Math\.random\(\)|\brandom\.(?:randint|choice|random)\(|\bmt_rand\("),
    ("P0", "b", "Verifikasi TLS dimatikan", r"rejectUnauthorized\s*:\s*false|verify\s*=\s*False|InsecureSkipVerify\s*:\s*true|NODE_TLS_REJECT_UNAUTHORIZED"),
    ("P1", "b", "Kemungkinan SSRF", r"(?<![\w.])(?:fetch|axios(?:\.\w+)?|requests\.\w+|http\.get)\(\s*(?:req\.|request\.|body\.|params\.)"),
    ("P2", "b", "Webhook (cek signature dan duplikat)", r"(?i)[\"'/]\w*webhook\w*[\"'/]|def\s+\w*webhook|function\s+\w*webhook"),
    ("P3", "b", "CORS terbuka", r"(?i)access-control-allow-origin[\"']?\s*[,:]\s*[\"']\*|\bcors\(\s*\)|allow_origins\s*=\s*\[\s*[\"']\*|CORS_ALLOW_ALL_ORIGINS\s*=\s*True"),
    ("P1", "b", "Proteksi dilepas", r"csrf_exempt|AllowAny\b|permitAll\(\)|(?i:skip_?auth|bypass_?auth|disable_?auth)|//\s*(?:app|router)\.use\([^\n]*auth"),
    ("P2", "b", "Mode debug", r"\bDEBUG\s*=\s*True|APP_DEBUG\s*=\s*true|debug\s*=\s*True"),
    ("P2", "b", "Detail error dikirim ke client", r"(?:json|send)\([^\n]*(?:err|error|e)\.stack|traceback\.format_exc\("),
    ("P1", "b", "Uang memakai float", r"(?i)\b(?:price|amount|total|balance|harga|saldo)\w*[\"']?\s*:?\s+(?:float|double|real)\b|(?:FloatField|->(?:float|double))\([^\n]*(?:price|amount|total|balance|harga|saldo)|(?:price|amount|total|balance|harga|saldo)\w*\s*=\s*models\.FloatField"),
    ("P1", "b", "Migration menghapus data", r"(?i)\bdrop\s+(?:table|column)\b|\btruncate\s+table\b|dropColumn\(|op\.drop_(?:column|table)\("),
    ("P3", "b", "Select semua kolom", r"(?i)select\s+\*\s+from|\.select\(\s*(?:[\"']\*[\"'])?\s*\)"),
    ("P2", "b", "Query di dalam loop (N+1)", r"(?:for\s*\([^\n]*\)\s*\{|\.map\(\s*async[^\n]*\{)[^}]{0,300}await\s+(?:prisma|db|supabase|pool|knex|\w+Repository|\w+Model)\b"),
    # Everywhere
    ("P2", "*", "URL HTTP tanpa enkripsi", r"[\"']http://(?!localhost|127\.|10\.|192\.168\.|schemas\.|www\.w3\.org|www\.apple\.com|ns\.adobe)[^\"']+"),
    ("P2", "*", "Data sensitif di log", r"(?i)(?:console\.\w+|logger\.\w+|logging\.\w+|debugPrint|\bprint|Log\.[dievw]|Log::\w+|NSLog)\s*\([^\n]*(?:token|password|authorization|secret|otp|req\.body|req\.headers)"),
    ("P3", "*", "Catch kosong", r"catch\s*(?:\([^)]*\))?\s*\{\s*(?://[^\n]*\s*)?\}|\.catch\(\s*\(\w*\)\s*=>\s*(?:\{\s*\}|null|undefined)\s*\)|except[^\n:]*:\s*\n?\s*pass\b"),
    ("P3", "*", "Test di-skip", r"\b(?:it|test|describe)\.(?:skip|only)\(|\bxit\(|skip:\s*true|@pytest\.mark\.skip"),
    ("P4", "*", "Mock, TODO, FIXME", r"\b(?:TODO|FIXME|HACK)\b|\b(?:mock|dummy|fake)(?:Data|User|Items|Response)\w*|(?i:lorem ipsum)"),
]
ONLY_IN = {"Firebase rules terbuka": (".rules", ".json"), "Firebase rules hanya cek login": (".rules",)}
NOT_IN_JSON = {"Webhook (cek signature dan duplikat)", "Mock, TODO, FIXME"}
LISTED_IN_TESTS = {"Test di-skip"}
PLATFORM_KEYS = {"m": {"mobile"}, "w": {"web"}, "b": {"backend"}, "c": {"mobile", "web"}, "*": {"mobile", "web", "backend"}}


def git(root, *args):
    try:
        r = subprocess.run(["git", "-C", root, "-c", "core.quotepath=off", *args],
                           capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=60)
        return r.stdout.splitlines() if r.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired):
        return None


def list_files(root):
    tracked = git(root, "ls-files", "--cached", "--others", "--exclude-standard")
    if tracked is not None:
        return [f for f in tracked if os.path.isfile(os.path.join(root, f))], True
    out = []
    for d, dirs, files in os.walk(root):
        dirs[:] = sorted(x for x in dirs if x not in SKIP_DIRS)
        out += [os.path.relpath(os.path.join(d, f), root).replace(os.sep, "/") for f in sorted(files)]
    return out, False


def detect(root, files):
    names = {os.path.basename(f) for f in files}
    deps = set()
    for f in files:
        if os.path.basename(f) == "package.json":
            try:
                with open(os.path.join(root, f), encoding="utf-8") as fh:
                    pkg = json.load(fh)
                deps |= set(pkg.get("dependencies") or {}) | set(pkg.get("devDependencies") or {})
            except (OSError, ValueError, AttributeError):
                pass
    found = set()
    if deps & MOBILE_DEPS or names & {"pubspec.yaml", "AndroidManifest.xml", "Info.plist", "Podfile"}:
        found.add("mobile")
    web = deps & WEB_DEPS
    if deps & {"expo", "react-native"}:
        web -= {"react-dom"}  # Expo's web support pulls in react-dom
    if web:
        found.add("web")
    if deps & SERVER_DEPS or names & {"go.mod", "composer.json", "Gemfile", "manage.py", "firebase.json", "firestore.rules"} \
            or any(f.endswith(".sql") or f.startswith("supabase/") for f in files):
        found.add("backend")
    return found or {"mobile", "web", "backend"}


def jwt_role(payload):
    try:
        return json.loads(base64.urlsafe_b64decode(payload + "=" * (-len(payload) % 4))).get("role")
    except Exception:
        return None


def redact(s):
    s = JWT.sub("<disamarkan>", s)
    for _, _, rx, _ in SECRETS:
        s = re.sub(rx, "<disamarkan>", s)
    return re.sub(r"[A-Za-z0-9+/_=-]{32,}", "<disamarkan>", s)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--platform", default="auto", help="auto, or a comma list of mobile, web, backend")
    ap.add_argument("--paths", nargs="*", default=[], help="scan only these folders or files")
    ap.add_argument("--max", type=int, default=15, help="locations listed per pattern")
    a = ap.parse_args()
    root = os.path.abspath(a.root)
    if not os.path.isdir(root):
        raise SystemExit(f"Folder tidak ditemukan: {root}")

    files, from_git = list_files(root)
    active = detect(root, files) if a.platform == "auto" else {p.strip() for p in a.platform.split(",")}
    scope = [p.replace("\\", "/").strip("/") for p in a.paths]
    if scope:
        files = [f for f in files if any(f == p or f.startswith(p + "/") for p in scope)]

    secrets = [(l, n, re.compile(r), strict) for l, n, r, strict in SECRETS]
    rules = [(l, n, re.compile(r, re.M)) for l, k, n, r in RULES if PLATFORM_KEYS[k] & active]
    strict_names = {n for _, n, _, s in SECRETS if s} | {"JWT service_role Supabase"}
    hits, scanned, skipped, sql = {}, 0, [], []

    def add(level, name, where, text=""):
        hits.setdefault((level, name), []).append((where, text))

    for rel in files:
        base = os.path.basename(rel)
        is_env = base.startswith(".env")
        p = os.path.join(root, rel)
        if base in LOCKS or os.path.islink(p):
            continue
        if not (is_env or base == "Podfile" or os.path.splitext(base)[1].lower() in EXTS):
            continue
        try:
            if os.path.getsize(p) > MAX_BYTES:
                skipped.append(rel)
                continue
            with open(p, encoding="utf-8", errors="replace") as fh:
                text = fh.read()
        except OSError:
            skipped.append(rel)
            continue
        scanned += 1
        lines = text.split("\n")
        if rel.endswith(".sql"):
            sql.append((rel, text))
        for i, line in enumerate(lines, 1):
            for l, n, rx, _ in secrets:
                if rx.search(line):
                    # A secret in a local .env is normal; one that reached Git is reported separately
                    add("P4", "Secret di file .env (wajar kalau tidak masuk Git dan tidak ter-bundle)", f"{rel}:{i}") if is_env \
                        else add(l, n, f"{rel}:{i}")
            for m in JWT.finditer(line):
                if jwt_role(m.group(1)) == "service_role":
                    add("P0", "JWT service_role Supabase", f"{rel}:{i}")
        for l, n, rx in rules:
            if (n in ONLY_IN and not rel.endswith(ONLY_IN[n])) or (n in NOT_IN_JSON and rel.endswith(".json")):
                continue
            last = 0
            for m in rx.finditer(text):
                ln = text.count("\n", 0, m.start()) + 1
                if ln != last:
                    last = ln
                    shown = lines[ln - 1].split("=")[0] if is_env else lines[ln - 1]  # env files: names only
                    add(l, n, f"{rel}:{ln}", redact(shown.strip())[:140])

    if "backend" in active and sql:
        name = r'((?:"?\w+"?\.)?"?\w+"?)'
        norm = lambda t: t.replace('"', "").lower().removeprefix("public.")
        on = {norm(x) for x in re.findall(r"(?i)alter\s+table\s+(?:if\s+exists\s+)?(?:only\s+)?" + name +
                                          r"\s+(?:enable|force)\s+row\s+level", "\n".join(t for _, t in sql))}
        for rel, t in sql:
            for m in re.finditer(r"(?i)create\s+table\s+(?:if\s+not\s+exists\s+)?" + name, t):
                if norm(m.group(1)) not in on:
                    add("P1", "Tabel SQL tanpa ENABLE ROW LEVEL SECURITY (relevan untuk Supabase)",
                        f"{rel}:{t.count(chr(10), 0, m.start()) + 1}", m.group(1))

    notes = []
    tracked = git(root, "ls-files")
    if tracked is None:
        notes.append("Bukan repo Git, atau Git tidak tersedia: file sensitif di Git dan riwayatnya TIDAK dicek.")
    else:
        now = {x for x in tracked if SENSITIVE.search(x)}
        for x in sorted(now):
            add("P0", "File sensitif masuk Git", x)
        past = git(root, "log", "--all", "--diff-filter=A", "--name-only", "--format=", "--relative")
        if past is None:
            notes.append("Riwayat Git gagal dibaca.")
        else:
            for x in sorted({x for x in past if SENSITIVE.search(x)} - now):
                add("P0", "File sensitif pernah masuk riwayat Git", x)
        if git(root, "rev-parse", "--is-shallow-repository") == ["true"]:
            notes.append("Clone ini shallow: riwayat Git yang lama tidak terlihat.")
        notes.append("Git dicek untuk seluruh repo, termasuk di luar --paths. Riwayat dicek dari nama file saja; untuk isinya, pakai gitleaks kalau tersedia.")
    strict_names |= {"File sensitif masuk Git", "File sensitif pernah masuk riwayat Git"}

    print(f"# Kandidat audit: {scanned} file dipindai · platform: {', '.join(sorted(active))}\n")
    print("Ini kandidat, bukan temuan. Cek tiap lokasi sebelum dilaporkan. Level hanya titik awal.\n")
    for (l, n), items in sorted(hits.items(), key=lambda kv: (kv[0][0], kv[0][1])):
        hidden = []
        if n not in strict_names and n not in LISTED_IN_TESTS:
            hidden = [x for x in items if NON_APP.search(x[0].rsplit(":", 1)[0])]
            items = [x for x in items if x not in hidden]
        extra = f", plus {len(hidden)} di test, contoh, atau dokumen" if hidden else ""
        print(f"## {l} · {n} ({len(items)}{extra})")
        for where, text in items[:a.max]:
            print(f"- {where}" + (f"  `{text}`" if text else ""))
        if len(items) > a.max:
            print(f"- ... {len(items) - a.max} lagi, pakai --max untuk melihat semua")
        print()
    if not hits:
        print("Tidak ada pola yang cocok. Ini BUKAN bukti aman; lanjutkan audit manual.\n")
    notes.append("Daftar file dari git: file yang di-ignore, seperti folder native hasil generate, tidak dipindai."
                 if from_git else "Bukan repo Git: semua folder dipindai kecuali " + ", ".join(sorted(SKIP_DIRS)) + ".")
    if scope:
        notes.append("Hanya dipindai: " + ", ".join(scope))
    if skipped:
        notes.append(f"{len(skipped)} file dilewati karena terlalu besar atau gagal dibaca: " + ", ".join(skipped[:5]))
    print("## Catatan")
    for x in notes:
        print(f"- {x}")


if __name__ == "__main__":
    main()
