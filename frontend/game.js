import { displayRank } from "./state.js";

const $ = (selector) => document.querySelector(selector);
const svgNS = "http://www.w3.org/2000/svg";
const suits = { s: "♠", h: "♥", d: "♦", c: "♣" };
const suitNames = { s: "spades", h: "hearts", d: "diamonds", c: "clubs" };
const rankNames = { A: "Ace", K: "King", Q: "Queen", J: "Jack", T: "Ten" };
let sessionId;
let spot = null;
let busy = false;

function getSessionId() {
  if (sessionId) return sessionId;
  try {
    const stored = localStorage.getItem("gutcheck_session");
    if (stored && stored.length <= 64) return (sessionId = stored);
  } catch (_) { /* Storage may be blocked. */ }
  sessionId = crypto.randomUUID();
  try { localStorage.setItem("gutcheck_session", sessionId); } catch (_) { /* Keep the page session. */ }
  return sessionId;
}

// Describe a single signed guess error in percentage points.
export function describeError(error) {
  if (Math.abs(error) < 0.01) return "Spot on";
  return `You ${error > 0 ? "overestimated" : "underestimated"} by ${(Math.abs(error) * 100).toFixed(1)} points`;
}

// Describe the average signed error in percentage points.
export function describeBias(meanSignedError) {
  if (Math.abs(meanSignedError) < 0.001) return "Your guesses are unbiased on average";
  return `You ${meanSignedError > 0 ? "overestimate" : "underestimate"} by ${(Math.abs(meanSignedError) * 100).toFixed(1)} points on average`;
}

// Convert a nonempty calibration bin to a chart point.
export function binPoint(bin) {
  if (!bin.count || bin.mean_guess == null || bin.mean_true == null) return null;
  return { x: bin.mean_guess, y: bin.mean_true, r: Math.min(12, 4 + Math.sqrt(bin.count) * 1.5), hollow: !bin.enough };
}

function setError(selector, message = "") {
  const box = $(selector);
  box.textContent = message;
  box.hidden = !message;
}

async function api(url, options) {
  let response;
  try { response = await fetch(url, options); }
  catch (_) { throw new Error("Could not reach the server. Please try again."); }
  let data;
  try { data = await response.json(); }
  catch (_) { throw new Error("The server returned an unexpected response."); }
  if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "The request could not be completed.");
  return data;
}

function cardElement(card) {
  const rank = displayRank(card[0]);
  const slot = document.createElement("div");
  slot.className = "slot filled";
  slot.setAttribute("aria-label", `${rankNames[card[0]] || rank} of ${suitNames[card[1]]}`);
  const face = document.createElement("span");
  face.className = `card-face ${card[1] === "h" || card[1] === "d" ? "red" : "black"}${rank === "10" ? " ten" : ""}`;
  const rankText = document.createElement("span");
  rankText.textContent = rank;
  const suitText = document.createElement("span");
  suitText.textContent = suits[card[1]];
  suitText.setAttribute("aria-hidden", "true");
  face.append(rankText, suitText);
  slot.append(face);
  return slot;
}

function renderCards(cards, selector) {
  const container = $(selector);
  container.replaceChildren(...cards.map(cardElement));
}

async function newSpot() {
  if (busy) return;
  busy = true;
  $("#new-spot-button").disabled = true;
  $("#next-spot-button").disabled = true;
  setError("#game-error");
  $("#game-status").textContent = "Dealing a new spot...";
  try {
    spot = await api("/api/scenario");
    $("#game-street").textContent = spot.street;
    renderCards(spot.hole, "#game-hole");
    renderCards(spot.board, "#game-board");
    $("#game-board").textContent ||= "No community cards yet";
    $("#guess-slider").value = "50";
    $("#guess-value").textContent = "50%";
    $("#game-empty").hidden = true;
    $("#game-spot").hidden = false;
    $("#game-reveal").hidden = true;
    $("#game-guess-controls").hidden = false;
    $("#game-status").textContent = "";
  } catch (error) {
    $("#game-status").textContent = "";
    setError("#game-error", error.message);
  } finally {
    busy = false;
    $("#new-spot-button").disabled = false;
    $("#next-spot-button").disabled = false;
  }
}

async function lockGuess() {
  if (busy || !spot) return;
  busy = true;
  const guess = Number($("#guess-slider").value) / 100;
  $("#lock-guess-button").disabled = true;
  $("#guess-slider").disabled = true;
  setError("#game-error");
  $("#game-status").textContent = "Calculating the true equity...";
  try {
    const result = await api("/api/guess", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ session_id: getSessionId(), hole: spot.hole, board: spot.board, guess }),
    });
    $("#reveal-guess").textContent = `${(guess * 100).toFixed(1)}%`;
    $("#reveal-true").textContent = `${(result.true_equity * 100).toFixed(1)}%`;
    $("#reveal-method").textContent = result.method === "exact" ? "exact" : "estimated";
    $("#reveal-error").textContent = describeError(result.error);
    $("#save-notice").hidden = result.saved;
    $("#game-guess-controls").hidden = true;
    $("#game-reveal").hidden = false;
    $("#game-status").textContent = "";
    await refreshStats();
  } catch (error) {
    $("#game-status").textContent = "";
    setError("#game-error", error.message);
  } finally {
    busy = false;
    $("#lock-guess-button").disabled = false;
    $("#guess-slider").disabled = false;
  }
}

function svg(name, attrs = {}, text = "") {
  const element = document.createElementNS(svgNS, name);
  for (const [key, value] of Object.entries(attrs)) element.setAttribute(key, String(value));
  element.textContent = text;
  return element;
}

function drawChart(bins, count) {
  const chart = svg("svg", { viewBox: "0 0 320 310", role: "img", "aria-label": `Calibration chart for ${count} guesses. Dots compare your average guess with true equity.` });
  chart.append(svg("line", { x1: 44, y1: 260, x2: 274, y2: 260, class: "chart-axis" }), svg("line", { x1: 44, y1: 260, x2: 44, y2: 30, class: "chart-axis" }));
  chart.append(svg("line", { x1: 44, y1: 260, x2: 264, y2: 40, class: "chart-perfect" }));
  chart.append(svg("text", { x: 163, y: 278, class: "chart-label", "text-anchor": "middle" }, "Your guess (0–100%)"));
  chart.append(svg("text", { x: 16, y: 151, class: "chart-label", transform: "rotate(-90 16 151)", "text-anchor": "middle" }, "True equity (0–100%)"));
  chart.append(svg("text", { x: 53, y: 247, class: "chart-tick" }, "0"), svg("text", { x: 258, y: 278, class: "chart-tick" }, "100"), svg("text", { x: 22, y: 45, class: "chart-tick" }, "100"));
  chart.append(svg("text", { x: 158, y: 142, class: "chart-perfect-label" }, "perfectly calibrated"));
  for (const bin of bins) {
    const point = binPoint(bin);
    if (!point) continue;
    const x = 44 + point.x * 220;
    const y = 260 - point.y * 220;
    chart.append(svg("circle", { cx: x, cy: y, r: point.r, class: point.hollow ? "chart-dot hollow" : "chart-dot" }));
    if (point.hollow) chart.append(svg("text", { x: Math.min(x + point.r + 3, 270), y: y - point.r - 2, class: "chart-few" }, "few guesses"));
  }
  $("#calibration-chart").replaceChildren(chart);
}

function renderStats(stats) {
  $("#stats-empty").hidden = stats.count > 0;
  $("#stats-content").hidden = stats.count === 0;
  if (!stats.count) return;
  $("#stats-count").textContent = `${stats.count} ${stats.count === 1 ? "guess" : "guesses"}`;
  $("#stats-bias").textContent = describeBias(stats.mean_signed_error);
  $("#stats-abs").textContent = `Average absolute error: ${(stats.mean_abs_error * 100).toFixed(1)} points`;
  drawChart(stats.bins, stats.count);
  const body = $("#street-stats");
  body.replaceChildren();
  for (const street of ["preflop", "flop", "turn", "river"]) {
    const item = stats.by_street[street];
    if (!item) continue;
    const row = document.createElement("tr");
    for (const value of [street, item.count, `${(item.mean_signed_error * 100).toFixed(1)} pts`, `${(item.mean_abs_error * 100).toFixed(1)} pts`]) {
      const cell = document.createElement(row.children.length ? "td" : "th");
      cell.textContent = value;
      row.append(cell);
    }
    body.append(row);
  }
}

async function refreshStats() {
  setError("#stats-error");
  try { renderStats(await api(`/api/stats?session_id=${encodeURIComponent(getSessionId())}`)); }
  catch (error) { setError("#stats-error", error.message); }
}

function openTab(game) {
  $("#calculator-section").hidden = game;
  $("#game-section").hidden = !game;
  $("#calculator-tab").classList.toggle("active", !game);
  $("#game-tab").classList.toggle("active", game);
  $("#calculator-tab").setAttribute("aria-pressed", String(!game));
  $("#game-tab").setAttribute("aria-pressed", String(game));
  if (game) void refreshStats();
}

$("#calculator-tab").addEventListener("click", () => openTab(false));
$("#game-tab").addEventListener("click", () => openTab(true));
$("#new-spot-button").addEventListener("click", newSpot);
$("#next-spot-button").addEventListener("click", newSpot);
$("#lock-guess-button").addEventListener("click", lockGuess);
$("#guess-slider").addEventListener("input", (event) => { $("#guess-value").textContent = `${event.target.value}%`; });
