import express from "express";
import { spawn, type ChildProcess } from "node:child_process";
import { createInterface } from "node:readline";
import { appendFileSync, mkdirSync, readFileSync, readdirSync, existsSync } from "node:fs";
import { join } from "node:path";

const app = express();
const root = import.meta.dirname;
const output = join(root, "downloads", "test_1925_metadata");
const logs = join(root, "logs");
mkdirSync(logs, { recursive: true });

let worker: ChildProcess | undefined;
let phase = "Ready";
let count = 0;
let skipped = 0;
let activity: string[] = [];
let accepted: string[] = [];
let logPath = "";

function escape(value: string): string {
  return value.replace(/[&<>"']/g, character => ({
    "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;",
  })[character]!);
}

function record(line: string) {
  appendFileSync(logPath, line + "\n");
  activity.push(line);
  activity = activity.slice(-100);
  const progress = line.match(/^(\d+)\/100: (.+)$/);
  if (progress) {
    count = Number(progress[1]);
    accepted.push(progress[2]);
  }
  if (line.startsWith("Skip ")) skipped++;
}

function savedFiles(): string[] {
  if (!existsSync(output)) return [];
  return readdirSync(output).filter(name => name.endsWith(".json")).sort();
}

function status(): string {
  const running = Boolean(worker);
  const files = running || phase === "Complete" || phase === "Failed"
    ? accepted.map(identifier => identifier + ".json")
    : savedFiles();
  const rows = files.map(name => {
    let title = name.slice(0, -5);
    try {
      const document = JSON.parse(readFileSync(join(output, name), "utf8"));
      title = String(document.metadata?.title || title);
    } catch { /* Keep the filename visible if a saved document cannot be read. */ }
    return `<li><div><strong>${escape(title)}</strong><small>${escape(name)}</small></div>
      <a href="/metadata/${encodeURIComponent(name)}" download>JSON</a></li>`;
  }).join("");
  return `<section id="job" ${running ? 'hx-get="/status" hx-trigger="every 2s" hx-swap="outerHTML"' : ""}>
    <div class="run-heading"><div><p class="eyebrow">Metadata run</p><h2>${phase}</h2></div>
      <form hx-post="/run" hx-target="#job" hx-swap="outerHTML" hx-disabled-elt="find button">
        <button ${running ? "disabled" : ""}>${running ? "Downloading…" : phase === "Failed" ? "Retry metadata run" : "Download 100 metadata files"}</button>
      </form>
    </div>
    <div class="progress-label" role="status"><span>${count} of 100 accepted</span><span>${skipped} skipped</span></div>
    <progress value="${count}" max="100" aria-label="Accepted metadata items">${count}%</progress>
    <p class="hint">${running ? "Checking Archive metadata and applying the filters. Updates may arrive in batches." :
      phase === "Complete" ? "The run completed. Open the saved JSON files below." :
      phase === "Failed" ? "The run stopped before completion. Review the activity below, then retry." :
      "Existing metadata is reused when the downloader encounters it again."}</p>
    <details ${phase === "Failed" ? "open" : ""}><summary>Run activity</summary>
      <pre>${escape(activity.join("\n") || "Start a run to see its activity here.")}</pre>
    </details>
    <div class="results-heading"><h2>Saved metadata</h2><span>${files.length} files${running ? " in this run" : ""}</span></div>
    ${rows ? `<ul class="results">${rows}</ul>` : '<p class="empty">Accepted records will appear here.</p>'}
  </section>`;
}

app.use(express.static(join(root, "public")));
app.get("/status", (_request, response) => {
  response.set("Cache-Control", "no-store").send(status());
});
app.post("/run", (request, response) => {
  // This local app accepts mutations only from its own browser origin.
  const origin = request.get("origin");
  if (origin && origin !== `http://${request.get("host")}`) {
    response.sendStatus(403);
    return;
  }
  if (worker) {
    response.send(status());
    return;
  }
  count = 0;
  skipped = 0;
  activity = [];
  accepted = [];
  phase = "Running";
  logPath = join(logs, `metadata-${Date.now()}.log`);
  const child = spawn("python3", ["-u", "-B", join(root, "download_1925_metadata.py")], {
    cwd: root, stdio: ["ignore", "pipe", "pipe"],
  });
  worker = child;
  record("Starting the 1925 metadata run.");
  createInterface({ input: child.stdout! }).on("line", record);
  createInterface({ input: child.stderr! }).on("line", record);
  child.on("error", error => record(`Could not start downloader: ${error.message}`));
  child.on("close", code => {
    phase = code === 0 && count === 100 ? "Complete" : "Failed";
    record(`Run ${phase.toLowerCase()} (exit ${code}).`);
    worker = undefined;
  });
  response.send(status());
});
app.get("/metadata/:name", (request, response) => {
  const name = request.params.name;
  if (!/^[A-Za-z0-9_.-]+\.json$/.test(name) || !existsSync(join(output, name))) {
    response.sendStatus(404);
    return;
  }
  response.download(join(output, name), name);
});

const server = app.listen(3000, "127.0.0.1", () => {
  console.log("PDGo Queue is ready at http://127.0.0.1:3000");
});
function shutdown() {
  worker?.kill("SIGTERM");
  server.close(() => process.exit(0));
}
process.on("SIGINT", shutdown);
process.on("SIGTERM", shutdown);
