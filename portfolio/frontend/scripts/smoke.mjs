import { spawn } from "node:child_process";
import assert from "node:assert/strict";
import { mkdir, writeFile } from "node:fs/promises";
import path from "node:path";
import { setTimeout as wait } from "node:timers/promises";

const origin = process.env.SMOKE_URL ?? "http://127.0.0.1:3000";
const chrome = process.env.CHROME_PATH ?? "C:/Program Files/Google/Chrome/Application/chrome.exe";
const port = Number(process.env.CHROME_DEBUG_PORT ?? 9338);
const output = path.resolve("../screenshots/phase16");
await mkdir(output, { recursive: true });
const browser = spawn(chrome, [
  "--headless=new", "--disable-gpu", "--disable-background-networking", "--disable-sync",
  "--no-default-browser-check", "--no-first-run", "--remote-debugging-port=" + port,
  "--user-data-dir=" + path.resolve(".browser-profile", "smoke-"+process.pid), "about:blank",
], { stdio: "ignore", windowsHide: true });

let socket;
async function until(check, message) {
  for (let i = 0; i < 140; i++) {
    if (await check().catch(() => false)) return;
    await wait(125);
  }
  throw new Error(message);
}

try {
  let page;
  await until(async () => {
    const tabs = await (await fetch("http://127.0.0.1:" + port + "/json/list")).json();
    page = tabs.find(item => item.type === "page");
    return page;
  }, "Chrome DevTools did not start");
  socket = new WebSocket(page.webSocketDebuggerUrl);
  await new Promise((resolve, reject) => {
    socket.addEventListener("open", resolve, { once: true });
    socket.addEventListener("error", reject, { once: true });
  });
  let id = 0;
  const requests = new Map(), pageErrors = [];
  socket.addEventListener("message", event => {
    const message = JSON.parse(event.data);
    if (message.method === "Runtime.exceptionThrown") {
      pageErrors.push(message.params.exceptionDetails.exception?.description ?? message.params.exceptionDetails.text);
    }
    if (!message.id) return;
    const request = requests.get(message.id);
    requests.delete(message.id);
    if (message.error) request?.reject(new Error(message.error.message));
    else request?.resolve(message.result);
  });
  const cdp = (method, params = {}) => new Promise((resolve, reject) => {
    requests.set(++id, { resolve, reject });
    socket.send(JSON.stringify({ id, method, params }));
  });
  const evalPage = async expression => {
    const result = await cdp("Runtime.evaluate", { expression, returnByValue: true });
    if (result.exceptionDetails) throw new Error(result.exceptionDetails.text);
    return result.result.value;
  };
  const click = label => evalPage(
    'Array.from(document.querySelectorAll("button, a")).find(e => e.textContent.trim() === ' + JSON.stringify(label) + ')?.click()',
  );
  const has = value => evalPage("document.body.innerText.includes(" + JSON.stringify(value) + ")");
  async function go(route, title) {
    await cdp("Page.navigate", { url: origin + route });
    await until(() => evalPage('document.querySelector("h1")?.textContent === ' + JSON.stringify(title)), "Missing heading: " + title);
    await wait(400);
  }
  async function screenshot(name) {
    const result = await cdp("Page.captureScreenshot", { format:"png",captureBeyondViewport:false });
    await writeFile(path.join(output,name + ".png"),Buffer.from(result.data,"base64"));
  }

  await cdp("Page.enable");
  await cdp("Runtime.enable");
  await cdp("Emulation.setDeviceMetricsOverride", { width:1440,height:1100, deviceScaleFactor:1,mobile:false });
  const pages = [["/","Operations overview"],["/portal","Customer portal"],["/review","Human review"],["/explorer","Agent explorer"],["/evaluations","Evaluation lab"],["/root-cause","Root cause analysis"],
    ["/safety","Authorization and safety"],["/costs","Cost and latency"],["/health","System health"],["/case-study","Engineering case study"],["/architecture","Architecture"],["/about","About TicketSense"]];
  // Every route at three widths: no sideways scrolling and no text cut off inside a panel.
  const overflow = `(()=>{const w=document.documentElement;const out=[];if(w.scrollWidth>innerWidth)out.push("page "+w.scrollWidth);for(const e of document.querySelectorAll(".panel *")){if(e.closest(".table-scroll,.chart,pre,.sr-only"))continue;const r=e.getBoundingClientRect(),p=e.closest(".panel").getBoundingClientRect();if(r.width&&(r.right>p.right+1||r.left<p.left-1))out.push(e.className||e.tagName)}return out.slice(0,5).join(", ")})()`;
  async function full(name,width,height,mobile) {
    // Make the window as tall as the page, so the fixed sidebar reaches the bottom of the picture.
    const tall = Math.max(height, await evalPage("document.documentElement.scrollHeight"));
    await cdp("Emulation.setDeviceMetricsOverride", { width,height:tall,deviceScaleFactor:1,mobile });
    await wait(250);
    const { cssContentSize } = await cdp("Page.getLayoutMetrics");
    const shot = await cdp("Page.captureScreenshot", { format:"png",captureBeyondViewport:true,clip:{x:0,y:0,width:cssContentSize.width,height:cssContentSize.height,scale:1} });
    await writeFile(path.join(output,name+".png"),Buffer.from(shot.data,"base64"));
    await cdp("Emulation.setDeviceMetricsOverride", { width,height,deviceScaleFactor:1,mobile });
  }
  for (const [width,height,mobile] of [[1440,1100,false],[820,1100,false],[390,844,true]]) {
    await cdp("Emulation.setDeviceMetricsOverride", { width,height,deviceScaleFactor:1,mobile });
    for (const [route,title] of pages) {
      await go(route,title);
      assert.equal(await evalPage(overflow),"",`${route} overflows at ${width}px`);
      assert.equal(await evalPage('document.querySelector(".nav-active")?.getAttribute("href")'),route,"navigation does not mark "+route);
      if (width===1440) await full(route==="/" ? "overview" : route.slice(1),width,height,mobile);
      if (width===390 && ["/","/evaluations","/root-cause"].includes(route)) await full("mobile-"+(route==="/" ? "overview" : route.slice(1)),width,height,mobile);
    }
  }
  await cdp("Emulation.setDeviceMetricsOverride", { width:1440,height:1100, deviceScaleFactor:1,mobile:false });
  await go("/", "Operations overview");
  await until(() => evalPage('Boolean(document.querySelector(".recharts-bar"))'), "Analytics bars did not render");
  await go("/portal", "Customer portal");
  await click("Track an order");
  await until(() => evalPage('document.querySelector("textarea")?.value.includes("KRT-204801")'), "Example did not fill the input");
  await click("Submit ticket");
  await until(() => has("May 22, 2026"), "Mock tracking response did not arrive");
  await screenshot("portal-answer");
  await click("Clear conversation");
  await until(() => has("How can we help?"), "Clear did not reset conversation");
  await go("/review", "Human review");
  await click("Revise");
  await until(() => evalPage('Boolean(document.querySelector("textarea[aria-label=\'Revised response\']"))'), "Revision editor did not open");
  await evalPage('const area=document.querySelector("textarea"); Object.getOwnPropertyDescriptor(HTMLTextAreaElement.prototype,"value").set.call(area,"QA revised response"); area.dispatchEvent(new Event("input",{bubbles:true}));');
  await click("Save revision");
  await until(() => has("marked revised"), "Review revision did not save");
  await click("Approve");
  await until(() => has("marked approved"), "Approval did not update status");
  await click("Reject");
  await until(() => has("marked rejected"), "Rejection did not update status");
  await screenshot("review-decision");
  if (process.env.LOCAL_API_SMOKE === "1") {
    await go("/portal","Customer portal");
    const select = engine => evalPage('(()=>{const s=document.querySelector("#engine");s.value="'+engine+'";s.dispatchEvent(new Event("change",{bubbles:true}))})()');
    await select("svm");
    await click("Track an order");
    await click("Submit ticket");
    await until(()=>has("Queued for local review"),"SVM misclassification was not escalated");
    assert.equal(await has("change_order"),true,"Frozen SVM fixture result changed");
    assert.equal(await has("Agent blocked"),true);
    console.log("Known SVM error on the short tracking example: change_order. Safe escalation verified.");
    await click("Clear conversation");
    await select("hybrid");
    await click("Approved cached example");
    await click("Submit ticket");
    await until(()=>has("cached SMALL + offline SVM"),"Hybrid replay failed");
    await screenshot("hybrid");
    await click("Clear conversation");
    await select("llm");
    await click("Cancel an order");
    await click("Submit ticket");
    await until(()=>has("Queued for local review"),"Missing local escalation");
    await go("/review","Human review");
    await click("Load local queue");
    await until(()=>has("Please cancel order KRT-204802."),"Queue failed to load");
    await click("Approve");
    await until(()=>has("marked approved"),"API review failed");
    await click("Load local queue");
    await until(()=>evalPage('document.querySelector(".queue-list button")?.innerText.includes("Approved")'),"Missing saved approval");
    console.log("Local API passed: SVM escalation, hybrid cache, LLM cache miss, review.");
  }
  await go("/explorer", "Agent explorer");
  await evalPage('document.querySelectorAll(".queue-list button")[1].click()');
  await until(() => has("Wrong-order mutation blocked") && has("ESCALATE"), "Alternate trace did not render");
  await go("/evaluations", "Evaluation lab");
  if (process.env.LOCAL_API_SMOKE === "1") {
    await click("Load local results");
    await until(()=>has("First agent run 34.375%"),"Local evaluation snapshot failed");
  }
  await go("/architecture", "Architecture");
  await evalPage('Array.from(document.querySelectorAll(".arm-tabs button")).find(b=>b.innerText.startsWith("A1")).click()');
  await until(() => has("Its checker blocked 19 replies") .then(ok => ok || has("its checker blocked 19 replies")), "Version explorer did not switch");
  await go("/about", "About TicketSense");
  await evalPage('document.querySelector(".theme-toggle").click()');
  await until(() => evalPage('document.documentElement.dataset.theme === "dark"'), "Dark theme did not apply");
  await go("/", "Operations overview");
  await until(() => evalPage('document.documentElement.dataset.theme === "dark"'), "Dark theme did not persist");
  await screenshot("overview-dark");
  await evalPage('document.querySelector(".theme-toggle").click()');
  await cdp("Emulation.setDeviceMetricsOverride", { width:390,height:844,deviceScaleFactor:1,mobile:true });
  await go("/", "Operations overview");
  await evalPage('document.querySelector(".mobile-menu").click()');
  await until(() => evalPage('Boolean(document.querySelector(".shell-open"))'), "Mobile navigation did not open");
  await evalPage('document.querySelector(".nav-item[href=\'/portal\']").click()');
  await until(() => evalPage('document.querySelector("h1").textContent === "Customer portal" && !document.querySelector(".shell-open")'), "Mobile drawer did not close");
  assert.equal(await evalPage("document.documentElement.scrollWidth <= innerWidth"), true, "mobile horizontal overflow");
  await screenshot("mobile-portal");
  assert.deepEqual(pageErrors, []);
  console.log("Browser smoke passed: 12 routes at 3 widths, charts, order submission and clearing, review edits and actions, alternate trace, persistent theme and mobile navigation.");
} finally {
  socket?.close();
  browser.kill();
}


