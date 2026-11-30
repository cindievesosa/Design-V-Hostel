// STEP 2 driver: renders plate.html headless and writes <out>_color.png, <out>_mask.png, <out>_depth.png, <out>_camera.json
// usage: node shoot_plate.js <scene_dir containing model.glb + style.json> <out_prefix> [path/to/node_modules/three]
// needs: playwright (+ its chromium), three@0.160.0 (npm install three@0.160.0)
const fs = require("fs"), path = require("path");
let chromium;
try { ({ chromium } = require("playwright")); } catch { ({ chromium } = require("/opt/node-tools/node_modules/playwright")); }
const [sceneDir, out, threeDir = path.join(process.cwd(), "node_modules/three")] = process.argv.slice(2);
if (!sceneDir || !out) { console.error("usage: node shoot_plate.js <scene_dir> <out_prefix> [three_dir]"); process.exit(1); }
const HERE = __dirname;
const TYPES = { ".html": "text/html", ".js": "text/javascript", ".json": "application/json", ".glb": "model/gltf-binary" };

(async () => {
  const args = ["--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--ignore-gpu-blocklist"];
  const b = await chromium.launch({ args });
  for (const pass of ["color", "mask", "depth"]) {
    const p = await b.newPage({ viewport: { width: 800, height: 600 } });
    p.on("pageerror", e => console.log("page error:", e.message));
    p.on("console", m => { if (m.type() === "error") console.log("console:", m.text()); });
    // serve everything from disk: no web server needed
    await p.route("http://plate.local/**", async (route) => {
      const u = new URL(route.request().url()).pathname;
      let f;
      if (u.startsWith("/three/")) f = path.join(threeDir, u.slice(7));
      else if (u.startsWith("/scene/")) f = path.join(sceneDir, u.slice(7));
      else f = path.join(HERE, u.slice(1));
      if (!fs.existsSync(f)) return route.fulfill({ status: 404, body: "missing " + f });
      route.fulfill({ status: 200, body: fs.readFileSync(f), contentType: TYPES[path.extname(f)] || "application/octet-stream" });
    });
    await p.goto(`http://plate.local/plate.html?pass=${pass}`);
    await p.waitForFunction("window.DONE === true", null, { timeout: 600000 });
    const data = await p.evaluate(() => document.querySelector("canvas").toDataURL("image/png"));
    fs.writeFileSync(`${out}_${pass}.png`, Buffer.from(data.split(",")[1], "base64"));
    if (pass === "color") {
      const cam = await p.evaluate(() => window.CAMERA);
      fs.writeFileSync(`${out}_camera.json`, JSON.stringify(cam, null, 1));
      console.log("roles used (mesh count):", JSON.stringify(cam.roles_used));
    }
    await p.close();
  }
  await b.close();
  console.log(`wrote ${out}_color.png, ${out}_mask.png, ${out}_depth.png, ${out}_camera.json`);
})();
