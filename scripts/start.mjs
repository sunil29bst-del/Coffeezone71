// Production start: on first boot, copy the bundled content in ./data into the
// persistent DATA_DIR (e.g. a Railway volume), then start Next.js.
import { cpSync, existsSync, mkdirSync, readdirSync } from "fs";
import { spawn } from "child_process";
import path from "path";

const dataDir = process.env.DATA_DIR;
if (dataDir && path.resolve(dataDir) !== path.resolve("data")) {
  mkdirSync(dataDir, { recursive: true });
  for (const f of readdirSync("data")) {
    const target = path.join(dataDir, f);
    if (!existsSync(target)) {
      cpSync(path.join("data", f), target, { recursive: true });
      console.log(`Copied initial ${f} to ${dataDir}`);
    }
  }
}

const port = process.env.PORT || "3000";
const child = spawn("npx", ["next", "start", "-p", port, "-H", "0.0.0.0"], { stdio: "inherit" });
child.on("exit", (code) => process.exit(code ?? 0));
for (const sig of ["SIGTERM", "SIGINT"]) process.on(sig, () => child.kill(sig));
