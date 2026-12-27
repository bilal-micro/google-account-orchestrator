import { useCallback, useEffect, useMemo, useRef, useState } from "react";

type Layer = "client" | "api" | "service" | "data" | "external";
type StepStatus = "info" | "ok" | "warn" | "err";

interface NodeDef {
  id: string;
  x: number;
  y: number;
  w: number;
  h: number;
  title: string;
  sub: string;
  layer: Layer;
}

interface StepDef {
  node: string;
  edge: string | null;
  title: string;
  detail: string;
  payload?: Record<string, unknown>;
  status: StepStatus;
}

interface ScenarioDef {
  name: string;
  intro: string;
  steps: StepDef[];
}

interface LogEntry {
  step: StepDef;
  index: number;
}

const NODES: NodeDef[] = [
  { id: "operator", x: 30, y: 60, w: 190, h: 70, title: "Operator UI", sub: "generating.html", layer: "client" },
  { id: "views", x: 335, y: 60, w: 190, h: 70, title: "Django Views", sub: "app/views.py", layer: "api" },
  { id: "generator", x: 640, y: 60, w: 200, h: 70, title: "Generator Engine", sub: "generator.py", layer: "service" },
  { id: "proxy", x: 30, y: 240, w: 190, h: 70, title: "Proxy / VPN Layer", sub: "proxy.py · VPNSwapper", layer: "service" },
  { id: "gologin", x: 335, y: 240, w: 190, h: 70, title: "GoLogin Profile API", sub: "goLogin.py · api.gologin.com", layer: "external" },
  { id: "rate", x: 640, y: 240, w: 200, h: 70, title: "RateCreator", sub: "rate.py", layer: "service" },
  { id: "chrome", x: 30, y: 420, w: 190, h: 70, title: "Chrome + PyAutoGUI", sub: "undetected-chromedriver", layer: "service" },
  { id: "sms", x: 335, y: 420, w: 190, h: 70, title: "SMS-Activate API", sub: "SMSPVA.py · sms-activate.org", layer: "external" },
  { id: "db", x: 640, y: 420, w: 200, h: 70, title: "SQLite DB", sub: "Account · Proxy · RateLog", layer: "data" },
];

const EDGES: Record<string, string> = {
  "operator-views": "M 220 95 C 265 95, 290 95, 335 95",
  "views-generator": "M 525 95 C 570 95, 595 95, 640 95",
  "views-rate": "M 460 130 C 500 180, 560 210, 640 265",
  "views-proxy": "M 335 112 C 285 150, 250 235, 220 270",
  "generator-gologin": "M 690 130 C 640 175, 580 230, 525 270",
  "generator-proxy": "M 645 72 C 420 30, 190 130, 125 240",
  "generator-chrome": "M 690 130 C 580 260, 300 380, 185 420",
  "generator-sms": "M 720 130 C 690 230, 560 330, 470 420",
  "generator-db": "M 770 130 C 820 200, 820 350, 760 420",
  "gologin-proxy": "M 335 275 L 220 275",
  "rate-chrome": "M 640 290 C 480 345, 310 400, 220 440",
  "rate-db": "M 740 310 C 760 350, 760 385, 745 420",
  "sms-db": "M 525 455 L 640 455",
  "views-sms": "M 430 130 C 430 240, 430 320, 430 420",
};

const LAYER: Record<Layer, { fill: string; stroke: string; text: string }> = {
  client: { fill: "#0e2a44", stroke: "#1971c2", text: "#d0ebff" },
  api: { fill: "#0f3020", stroke: "#2f9e44", text: "#d3f9d8" },
  service: { fill: "#231842", stroke: "#6741d9", text: "#e5dbff" },
  data: { fill: "#3a200c", stroke: "#e8590c", text: "#ffe8cc" },
  external: { fill: "#1e242b", stroke: "#7c8a9a", text: "#f1f3f5" },
};

const STATUS_COLORS: Record<string, string> = {
  idle: "#8ea0bd",
  info: "#4cc9f0",
  ok: "#2dd4bf",
  warn: "#fbbf24",
  err: "#fb7185",
};

const STATUS_LABELS: Record<string, string> = {
  idle: "IDLE",
  info: "PROCESSING",
  ok: "SUCCESS",
  warn: "RETRY/WARN",
  err: "ERROR",
};

const PILL_CLASS: Record<StepStatus, string> = {
  info: "text-cyan-300 border-cyan-400/40 bg-cyan-400/10",
  ok: "text-teal-300 border-teal-400/40 bg-teal-400/10",
  warn: "text-amber-300 border-amber-400/40 bg-amber-400/10",
  err: "text-rose-300 border-rose-400/40 bg-rose-400/10",
};

const SCENARIOS: ScenarioDef[] = [
  {
    name: "Standard Account Flow",
    intro: "POST /generate_start → GoLogin → proxy allocation → Chrome signup → SMS OTP → Account verified.",
    steps: [
      { node: "operator", edge: "operator-views", title: "POST /generate_start", detail: "generating.html sends JSON from the Generate form.", payload: { number_allowed: 5, account_number: 3, use_proxy: true, use_vpn: false, ratio: 24 }, status: "info" },
      { node: "views", edge: "views-generator", title: "generteView.post", detail: "delay_value = 1440 / ratio; constructs generator(...) and calls generate(account_number).", payload: { delay_value: 60, generator: "generator(5, true, false, 60)" }, status: "info" },
      { node: "gologin", edge: "generator-gologin", title: "goLogin.getProfile()", detail: "Creates GoLogin profile via POST api.gologin.com/browser after random fingerprint lookup.", payload: { token: "•••• (gologin_gologin.token)", browserType: "chrome", os: "win", proxyEnabled: true }, status: "info" },
      { node: "proxy", edge: "gologin-proxy", title: "proxy.get_random_unique_proxy()", detail: "Selects a Proxy matching (verfied | unique_ip) & used=False, not attached to an Account.", payload: { IP: "203.0.113.10", Port: "8080", region: "random", unused: true }, status: "info" },
      { node: "chrome", edge: "generator-chrome", title: "uc.Chrome() launch", detail: "Launches Chrome with --user-data-dir under Generator/Data/accounts_data/<email> and --proxy-server.", payload: { args: ["--user-data-dir=.../accounts_data/<email>", "--proxy-server=http://203.0.113.10:8080", "--no-sandbox"], version_main: 122 }, status: "info" },
      { node: "chrome", edge: null, title: "enter_data() signup steps", detail: "Locale/cookies → name → birthday/gender → username → Account row created → password.", payload: { userName: "<random name>", email: "<name><year><id>@gmail.com", cookies: "[...]", verfied: false }, status: "info" },
      { node: "db", edge: "generator-db", title: "Account.objects.create()", detail: "Persists account immediately with verfied=False and proxy reference.", payload: { model: "Generator.Account", verfied: false, use_data: null }, status: "info" },
      { node: "sms", edge: "generator-sms", title: "SMS.get_number()", detail: "Random country; GET sms-activate.org handler_api getNumber(service=go).", payload: { country: "England (16)", response: "ACCESS_NUMBER:<id>:<phone>" }, status: "info" },
      { node: "sms", edge: "sms-db", title: "OTP poll + confirm", detail: "sleep(125) → getOTP until STATUS_OK; doneActivate(status=6); Number row persisted.", payload: { poll_interval_s: 125, status: "6", otp: "<redacted>" }, status: "ok" },
      { node: "db", edge: "generator-db", title: "Verify & cleanup", detail: "Account.verfied=True, use_data=id; Proxy.verfied=True; clear_unverfied_accounts() deletes remaining verfied=False rows.", payload: { Account: { verfied: true, use_data: "<profile-id>" }, Proxy: { verfied: true } }, status: "ok" },
      { node: "operator", edge: "operator-views", title: "HttpResponse('Done')", detail: "View returns plain text; template response.json() raises a client-side parse error (documented mismatch).", payload: { body: "Done", template_expects: "application/json" }, status: "warn" },
    ],
  },
  {
    name: "Review Campaign Burst (Paced Batch)",
    intro: "Sequential verified accounts reopen stored Chrome profiles and submit reviews via PyAutoGUI, then sleep(delay_value).",
    steps: [
      { node: "operator", edge: "operator-views", title: "POST /rate_start (multipart)", detail: "rating.html uploads link, number_traffic, stars, timer, and a newline-delimited review file.", payload: { link: "https://maps.google.com/...", number_traffic: 3, stars: 5, timer: 48, file: "reviews.txt" }, status: "info" },
      { node: "views", edge: "views-rate", title: "RateView.post", detail: "Decodes file, splits by \\r\\n, computes delay_value = 1440 / timer, prints FILES/POST.", payload: { delay_value: 30, reviews_loaded: 1, logged: ["request.FILES", "request.POST"] }, status: "info" },
      { node: "db", edge: "rate-db", title: "Verified account slice", detail: "RateCreator.start_rate selects Account.filter(verfied=True)[:number_rates].", payload: { queryset: "Account.objects.filter(verfied=True)[0:3]", count: 3 }, status: "info" },
      { node: "chrome", edge: "rate-chrome", title: "Restore Chrome profile", detail: "Reuses --user-data-dir from Account.use_data and account.proxy; version_main=122, sequential launches.", payload: { user_data_dir: "Generator/Data/accounts_data/<use_data>", proxy: "http://203.0.113.10:8080" }, status: "info" },
      { node: "chrome", edge: null, title: "Proxy dialog via PyAutoGUI", detail: "driver.get(google.com) then PyAutoGUI types proxy userName, Tab, paasword, Enter.", payload: { username: "<proxy user>", password: "••••" }, status: "info" },
      { node: "rate", edge: "views-rate", title: "Open target Maps URL", detail: "driver.get(link); rate() waits for body, clicks Reviews tab and 'Write a review'.", payload: { url: "<target link>", selectors: ["[role=tab]", "[aria-label='Write a review']"] }, status: "info" },
      { node: "chrome", edge: "rate-chrome", title: "Star + review submission", detail: "Tabs/Enter for stars; image-matches textarea.PNG and postbtn.PNG (confidence=.7); types contentRates[0].", payload: { stars: 5, templates: ["textarea.PNG", "postbtn.PNG"], content: "<review text>" }, status: "ok" },
      { node: "db", edge: "rate-db", title: "RateLog.objects.create()", detail: "Writes Link, Number_traffic_all, Number_traffic_sent, number_stars, account FK, content, time.", payload: { model: "Rate.RateLog", Number_traffic_sent: 0, number_stars: 5 }, status: "ok" },
      { node: "rate", edge: "rate-chrome", title: "Paced loop", detail: "time.sleep(delay_value) after each account; next account launches sequentially in the same request thread.", payload: { delay_value: 30, loop: "next account i+1" }, status: "info" },
      { node: "operator", edge: null, title: "HttpResponse(200)", detail: "Empty body returned after the batch; rating.html calls response.json() and throws (documented mismatch).", payload: { status: 200, body: "" }, status: "warn" },
    ],
  },
  {
    name: "Failure & Recovery Path",
    intro: "SMS-Activate error codes, phone rejection retries, and unverified account cleanup.",
    steps: [
      { node: "operator", edge: "operator-views", title: "POST /generate_start", detail: "Small number_allowed budget; no VPN (Swapper is not wired into active generator flow).", payload: { number_allowed: 1, account_number: 2, use_proxy: true, use_vpn: false, ratio: 24 }, status: "info" },
      { node: "sms", edge: "views-sms", title: "SMS.get_number() → NO_BALANCE", detail: "API returns NO_BALANCE; get_number maps it to 'NO FUNDS'.", payload: { response: "NO_BALANCE", mapped: "NO FUNDS" }, status: "err" },
      { node: "sms", edge: null, title: "SMS.cancelAll()", detail: "Loops access_ids with setStatus(status=8); on EARLY_CANCEL_DENIED sleeps 125s then retries; waits for ACCESS_CANCEL.", payload: { action: "setStatus", status: 8, retry_delay_s: 125 }, status: "warn" },
      { node: "chrome", edge: "generator-chrome", title: "Phone rejected by signup", detail: "Selenium detects .Ekjuhf.Jj6Lae / .o6cuMc.Jj6Lae; sleeps random delay and reacquires another number.", payload: { error_selector: ".Ekjuhf.Jj6Lae", next: "get_number()" }, status: "warn" },
      { node: "sms", edge: "generator-sms", title: "OTP poll returns WAIT", detail: "getOTP loops on WAIT; generator clicks back, calls cancelActivation(status=8), and reacquires a number.", payload: { status: "WAIT", action: "cancelActivation", next: "get_number()" }, status: "warn" },
      { node: "chrome", edge: "generator-chrome", title: "checkError() aborts account", detail: "'Error' in URL or Generator/media/Error.PNG detected → enter_data returns 'Error'; browser loop stops for that account.", payload: { url_contains: "error", template: "Error.PNG", result: "Error" }, status: "err" },
      { node: "db", edge: "generator-db", title: "clear_unverfied_accounts()", detail: "After the batch, deletes ALL Account rows with verfied=False (including rows not created in this run).", payload: { query: "Account.objects.filter(verfied=False)", side_effect: "global delete" }, status: "warn" },
    ],
  },
];

const STEP_INTERVAL = 1150;

export default function FlowSimulator() {
  const [scenarioIndex, setScenarioIndex] = useState(0);
  const [stepIndex, setStepIndex] = useState(-1);
  const [playing, setPlaying] = useState(true);
  const [entries, setEntries] = useState<LogEntry[]>([]);

  const pathRefs = useRef<Record<string, SVGPathElement | null>>({});
  const packetRef = useRef<SVGCircleElement | null>(null);
  const haloRef = useRef<SVGCircleElement | null>(null);
  const timerRef = useRef<number | null>(null);
  const rafRef = useRef<number | null>(null);
  const logRef = useRef<HTMLDivElement | null>(null);

  const scenario = SCENARIOS[scenarioIndex];

  const statusByNode = useMemo(() => {
    const map: Record<string, string> = {};
    for (const entry of entries) {
      map[entry.step.node] = entry.step.status;
    }
    return map;
  }, [entries]);

  const clearTimers = useCallback(() => {
    if (timerRef.current !== null) {
      window.clearTimeout(timerRef.current);
      timerRef.current = null;
    }
    if (rafRef.current !== null) {
      window.cancelAnimationFrame(rafRef.current);
      rafRef.current = null;
    }
  }, []);

  const animatePacket = useCallback((edgeId: string | null, onDone?: () => void) => {
    if (!edgeId) {
      onDone?.();
      return;
    }
    const path = pathRefs.current[edgeId];
    const packet = packetRef.current;
    const halo = haloRef.current;
    if (!path || !packet || !halo) {
      onDone?.();
      return;
    }
    const length = path.getTotalLength();
    const reduce = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduce) {
      const p = path.getPointAtLength(length);
      packet.setAttribute("cx", String(p.x));
      packet.setAttribute("cy", String(p.y));
      halo.setAttribute("cx", String(p.x));
      halo.setAttribute("cy", String(p.y));
      onDone?.();
      return;
    }
    const start = performance.now();
    const duration = 700;
    const tick = (now: number) => {
      const t = Math.min(1, (now - start) / duration);
      const eased = t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2;
      const p = path.getPointAtLength(length * eased);
      packet.setAttribute("cx", String(p.x));
      packet.setAttribute("cy", String(p.y));
      halo.setAttribute("cx", String(p.x));
      halo.setAttribute("cy", String(p.y));
      if (t < 1) {
        rafRef.current = window.requestAnimationFrame(tick);
      }
      if (t >= 1) onDone?.();
    };
    rafRef.current = window.requestAnimationFrame(tick);
  }, []);

  const resetSimulation = useCallback(
    (autoPlay = true) => {
      clearTimers();
      setStepIndex(-1);
      setEntries([]);
      setPlaying(autoPlay);
    },
    [clearTimers]
  );

  const selectScenario = useCallback(
    (index: number) => {
      setScenarioIndex(index);
      resetSimulation(true);
    },
    [resetSimulation]
  );

  useEffect(() => {
    if (!playing) return;
    const delay = stepIndex === -1 ? 300 : STEP_INTERVAL;
    const next = stepIndex + 1;
    timerRef.current = window.setTimeout(() => {
      if (next >= scenario.steps.length) {
        setPlaying(false);
        return;
      }
      const step = scenario.steps[next];
      animatePacket(step.edge);
      setEntries((cur) => [...cur, { step, index: next }]);
      setStepIndex(next);
    }, delay);
    return () => {
      if (timerRef.current !== null) {
        window.clearTimeout(timerRef.current);
        timerRef.current = null;
      }
    };
  }, [playing, stepIndex, scenario, animatePacket]);

  useEffect(() => {
    if (logRef.current) logRef.current.scrollTop = logRef.current.scrollHeight;
  }, [entries]);

  useEffect(() => () => clearTimers(), [clearTimers]);

  const togglePlay = () => {
    if (!playing && stepIndex >= scenario.steps.length - 1) {
      resetSimulation(true);
      return;
    }
    setPlaying((p) => !p);
  };

  const total = scenario.steps.length;
  const activeEdge = entries.length > 0 ? entries[entries.length - 1].step.edge : null;
  const done = Math.max(0, stepIndex + 1);
  const pct = total ? Math.round((done / total) * 100) : 0;

  return (
    <div className="min-h-screen bg-[#070b14] text-slate-100 p-4 md:p-6 antialiased">
      <div
        className="pointer-events-none fixed inset-0"
        style={{
          background:
            "radial-gradient(1100px 520px at 10% -10%, rgba(76,201,240,.16), transparent 60%), radial-gradient(900px 460px at 100% 0%, rgba(124,92,255,.16), transparent 55%)",
        }}
      />
      <div className="relative mx-auto max-w-[1360px]">
        <header className="flex flex-wrap items-start justify-between gap-4">
          <div>
            <span className="inline-flex items-center gap-1.5 rounded-full border border-cyan-400/35 bg-cyan-400/10 px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wider text-cyan-300">
              Archived Architecture Study · Read-only
            </span>
            <h1 className="mt-2 text-2xl font-bold tracking-tight">google-account-orchestrator — Flow Simulator</h1>
            <p className="mt-1 max-w-2xl text-sm leading-relaxed text-slate-400">
              Interactive reconstruction of the verified Django + Selenium pipeline: GoLogin fingerprint profiles, proxy pool
              allocation, SMS OTP polling, and PyAutoGUI review submission. Packet paths follow real call edges from{" "}
              <code className="font-mono text-xs text-sky-200">BOT/</code>; payloads are illustrative and contain no live credentials.
            </p>
          </div>
          <span className="inline-flex items-center rounded-full border border-slate-700/70 bg-slate-900/60 px-2.5 py-1 text-[11px] font-semibold uppercase tracking-wider text-slate-400">
            Zero dependencies · React + TS + Tailwind
          </span>
        </header>

        <div className="mt-4 flex flex-wrap items-center gap-2" role="toolbar" aria-label="Scenario controls">
          {SCENARIOS.map((s, i) => (
            <button
              key={s.name}
              type="button"
              onClick={() => selectScenario(i)}
              className={`rounded-xl border px-3.5 py-2 text-[13px] font-semibold transition ${
                i === scenarioIndex
                  ? "border-cyan-400/70 bg-cyan-400/15 text-cyan-100"
                  : "border-slate-700/70 bg-white/[0.03] text-slate-200 hover:border-cyan-400/50 hover:bg-cyan-400/10"
              }`}
            >
              {i + 1} · {s.name}
            </button>
          ))}
          <span className="flex-1" />
          <button
            type="button"
            onClick={togglePlay}
            className="rounded-xl border border-cyan-400/50 bg-gradient-to-br from-cyan-400/25 to-violet-500/25 px-3.5 py-2 text-[13px] font-semibold text-slate-100 hover:border-cyan-300"
          >
            {playing ? "Pause" : stepIndex >= scenario.steps.length - 1 ? "Replay" : "Play"}
          </button>
          <button
            type="button"
            onClick={() => resetSimulation(true)}
            className="rounded-xl border border-slate-700/70 bg-white/[0.03] px-3.5 py-2 text-[13px] font-semibold text-slate-200 hover:border-cyan-400/50 hover:bg-cyan-400/10"
          >
            Reset
          </button>
        </div>

        <div className="mt-3 mb-3 flex items-center gap-3">
          <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-slate-700/40">
            <div
              className="h-full rounded-full bg-gradient-to-r from-cyan-400 to-violet-500 transition-all duration-300"
              style={{ width: `${pct}%` }}
            />
          </div>
          <div className="min-w-[116px] text-right font-mono text-xs text-slate-400">
            Step {Math.min(done, total)} / {total}
          </div>
        </div>

        <div className="grid items-stretch gap-4 lg:grid-cols-[minmax(0,1.75fr)_minmax(320px,0.9fr)]">
          <section
            className="relative min-w-0 overflow-hidden rounded-2xl border border-slate-700/50 bg-slate-900/60 p-3 shadow-2xl backdrop-blur"
            aria-label="Architecture diagram"
          >
            <div
              className="pointer-events-none absolute inset-0"
              style={{
                backgroundImage:
                  "linear-gradient(rgba(120,150,200,.06) 1px, transparent 1px), linear-gradient(90deg, rgba(120,150,200,.06) 1px, transparent 1px)",
                backgroundSize: "32px 32px",
              }}
            />
            <svg viewBox="0 0 880 560" className="relative z-10 block h-auto w-full" role="img" aria-label="Architecture flow">
              <defs>
                <filter id="fs-glow" x="-60%" y="-60%" width="220%" height="220%">
                  <feGaussianBlur stdDeviation="3.2" result="blur" />
                  <feMerge>
                    <feMergeNode in="blur" />
                    <feMergeNode in="SourceGraphic" />
                  </feMerge>
                </filter>
                <marker id="fs-arrow" viewBox="0 0 10 10" refX="8.5" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse">
                  <path d="M 0 0 L 10 5 L 0 10 z" fill="#38506e" />
                </marker>
              </defs>

              <g>
                {Object.entries(EDGES).map(([id, d]) => (
                  <path key={id} d={d} fill="none" stroke="#26364d" strokeWidth="1.6" markerEnd="url(#fs-arrow)" />
                ))}
              </g>
              <g>
                {Object.entries(EDGES).map(([id, d]) => (
                  <path
                    key={id}
                    ref={(node) => {
                      pathRefs.current[id] = node;
                    }}
                    d={d}
                    fill="none"
                    stroke={activeEdge === id ? "#4cc9f0" : "transparent"}
                    strokeWidth="2.6"
                    filter={activeEdge === id ? "url(#fs-glow)" : undefined}
                  />
                ))}
              </g>

              <g>
                {NODES.map((n) => {
                  const palette = LAYER[n.layer];
                  const status = statusByNode[n.id] || "idle";
                  const color = STATUS_COLORS[status] || STATUS_COLORS.idle;
                  const label = STATUS_LABELS[status] || STATUS_LABELS.idle;
                  const badgeWidth = status === "idle" ? 68 : 94;
                  return (
                    <g key={n.id} transform={`translate(${n.x}, ${n.y})`}>
                      <rect
                        width={n.w}
                        height={n.h}
                        rx="13"
                        fill={palette.fill}
                        stroke={status === "idle" ? palette.stroke : color}
                        strokeWidth={status === "idle" ? 1.8 : 2.6}
                        filter={status === "idle" ? undefined : "url(#fs-glow)"}
                      />
                      <text x={n.w / 2} y={28} textAnchor="middle" fill={palette.text} fontSize="13" fontWeight="700">
                        {n.title}
                      </text>
                      <text x={n.w / 2} y={45} textAnchor="middle" fill="#9fb2cc" fontSize="9.5" fontFamily="ui-monospace, monospace">
                        {n.sub}
                      </text>
                      <rect
                        x={n.w / 2 - badgeWidth / 2}
                        y={n.h - 18}
                        width={badgeWidth}
                        height="14"
                        rx="7"
                        fill="rgba(2, 6, 14, 0.6)"
                        stroke={color}
                        strokeWidth="1"
                      />
                      <text
                        x={n.w / 2}
                        y={n.h - 8}
                        textAnchor="middle"
                        fill={color}
                        fontSize="8.5"
                        fontWeight="700"
                        letterSpacing=".04em"
                        fontFamily="ui-monospace, monospace"
                      >
                        {label}
                      </text>
                    </g>
                  );
                })}
              </g>

              <g opacity={entries.length > 0 ? 1 : 0}>
                <circle ref={haloRef} r="9" fill="rgba(76,201,240,0.22)" />
                <circle ref={packetRef} r="4.5" fill="#e6fbff" filter="url(#fs-glow)" />
              </g>
            </svg>
          </section>

          <aside
            className="flex min-w-0 flex-col rounded-2xl border border-slate-700/50 bg-slate-900/60 p-3.5 shadow-2xl backdrop-blur lg:max-h-[700px]"
            aria-label="Live event log"
          >
            <h2 className="text-sm font-bold tracking-wide">Live Event Log</h2>
            <p className="mt-1 mb-2.5 text-xs leading-relaxed text-slate-400">
              Selected scenario: <strong className="text-slate-200">{scenario.name}</strong>. Sequential execution — no hidden queues.
            </p>
            <div ref={logRef} className="min-h-[280px] flex-1 overflow-y-auto pr-1" aria-live="polite">
              {entries.length === 0 && (
                <div className="px-1.5 py-4 text-xs leading-relaxed text-slate-400">{scenario.intro}</div>
              )}
              {entries.map(({ step, index }) => (
                <div
                  key={`${scenarioIndex}-${index}`}
                  className="mb-2 rounded-xl border border-slate-700/40 bg-[#060a14]/70 p-2.5"
                >
                  <div className="mb-1 flex flex-wrap items-center gap-2">
                    <span className="font-mono text-[10px] text-cyan-300">#{String(index + 1).padStart(2, "0")}</span>
                    <span className="text-xs font-bold">{step.title}</span>
                    <span className={`rounded-full border px-1.5 py-0.5 text-[10px] font-bold uppercase tracking-wide ${PILL_CLASS[step.status]}`}>
                      {step.status === "ok" ? "Success" : step.status === "warn" ? "Retry / Warn" : step.status === "err" ? "Error" : "Processing"}
                    </span>
                  </div>
                  <div className="text-xs leading-relaxed text-slate-300">{step.detail}</div>
                  {step.payload && (
                    <pre className="mt-1.5 overflow-x-auto whitespace-pre-wrap break-words rounded-lg bg-black/40 p-1.5 font-mono text-[11px] leading-snug text-sky-200">
                      {JSON.stringify(step.payload, null, 2)}
                    </pre>
                  )}
                </div>
              ))}
            </div>
            <p className="mt-2 text-[11px] leading-relaxed text-slate-500">
              Diagram reflects synchronous Django views and <code className="font-mono">time.sleep</code> pacing. No Celery,
              Redis, Docker, or async workers exist in the repository.
            </p>
          </aside>
        </div>
      </div>
    </div>
  );
}
