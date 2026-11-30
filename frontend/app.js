import { RANKS, SUITS, canRun, displayRank, formatResult, toggleCard } from "./state.js";

const suitSymbols = { s: "♠", h: "♥", d: "♦", c: "♣" };
const suitNames = { s: "spades", h: "hearts", d: "diamonds", c: "clubs" };
const rankNames = { A: "Ace", K: "King", Q: "Queen", J: "Jack", "10": "Ten" };

const cardGrid = document.querySelector("#card-grid");
const holeSlots = document.querySelector("#hole-slots");
const boardSlots = document.querySelector("#board-slots");
const runButton = document.querySelector("#run-button");
const clearButton = document.querySelector("#clear-button");
const hint = document.querySelector("#selection-hint");
const status = document.querySelector("#status");
const resultPanel = document.querySelector("#result-panel");
const simulationCount = document.querySelector("#simulation-count");

let selection = { hole: [], board: [] };
let running = false;

function cardLabel(card) {
  const rank = displayRank(card[0]);
  return `${rankNames[rank] || rank} of ${suitNames[card[1]]}`;
}

function cardFace(card) {
  const red = card[1] === "h" || card[1] === "d";
  const rank = displayRank(card[0]);
  return `<span class="card-face ${red ? "red" : "black"} ${rank === "10" ? "ten" : ""}"><span>${rank}</span><span aria-hidden="true">${suitSymbols[card[1]]}</span></span>`;
}

function renderSlots(element, cards, length, label) {
  element.replaceChildren();
  for (let index = 0; index < length; index += 1) {
    const card = cards[index];
    const slot = document.createElement("div");
    slot.className = `slot ${card ? "filled" : "empty"}`;
    slot.setAttribute("aria-label", card ? `${label} ${index + 1}: ${cardLabel(card)}` : `${label} ${index + 1}: empty`);
    if (card) {
      slot.innerHTML = cardFace(card);
    } else {
      slot.textContent = "+";
    }
    element.append(slot);
  }
}

function selectionHint() {
  if (selection.hole.length < 2) return "Choose two cards for your hand.";
  if ([1, 2].includes(selection.board.length)) return "Add a third board card or remove the selected board cards to run preflop.";
  if (selection.board.length === 0) return "Ready for a preflop estimate. Add three board cards for a flop.";
  if (selection.board.length === 3) return "Ready for a flop estimate. Add one card for the turn.";
  if (selection.board.length === 4) return "Ready for an exact turn result. Add one card for the river.";
  return "Ready for an exact river result.";
}

function render() {
  renderSlots(holeSlots, selection.hole, 2, "Hand");
  renderSlots(boardSlots, selection.board, 5, "Board");
  hint.textContent = selectionHint();
  runButton.disabled = running || !canRun(selection);
  runButton.textContent = running ? "Running…" : "Run equity";
  clearButton.disabled = running || (!selection.hole.length && !selection.board.length);
  simulationCount.disabled = running;

  for (const button of cardGrid.querySelectorAll("button")) {
    const card = button.dataset.card;
    const location = selection.hole.includes(card) ? "hand" : selection.board.includes(card) ? "board" : null;
    button.setAttribute("aria-pressed", location ? "true" : "false");
    button.classList.toggle("selected", Boolean(location));
    button.disabled = running || (!location && selection.hole.length === 2 && selection.board.length === 5);
    button.title = location ? `${cardLabel(card)} in ${location}; click to remove` : cardLabel(card);
  }
}

function showStatus(message, isError = false) {
  status.textContent = message;
  status.classList.toggle("error", isError);
}

function showResult(result) {
  const display = formatResult(result);
  document.querySelector("#equity-value").textContent = display.equity;
  document.querySelector("#margin-value").textContent = display.margin ? `${display.margin} margin of error (95%)` : "No sampling error";
  document.querySelector("#method-value").textContent = display.method;
  document.querySelector("#cases-value").textContent = display.cases;
  document.querySelector("#wins-value").textContent = display.wins;
  document.querySelector("#ties-value").textContent = display.ties;
  document.querySelector("#losses-value").textContent = display.losses;
  document.querySelector("#wins-bar").style.width = display.wins;
  document.querySelector("#ties-bar").style.width = display.ties;
  document.querySelector("#losses-bar").style.width = display.losses;
  resultPanel.hidden = false;
}

for (const suit of SUITS) {
  const row = document.createElement("div");
  row.className = "suit-row";
  row.setAttribute("aria-label", suitNames[suit]);
  const label = document.createElement("span");
  label.className = `suit-label ${suit === "h" || suit === "d" ? "red" : ""}`;
  label.textContent = suitSymbols[suit];
  label.setAttribute("aria-hidden", "true");
  row.append(label);
  for (const rank of RANKS) {
    const card = `${rank}${suit}`;
    const button = document.createElement("button");
    button.type = "button";
    button.className = "pick-card";
    button.dataset.card = card;
    button.setAttribute("aria-label", cardLabel(card));
    button.innerHTML = cardFace(card);
    button.addEventListener("click", () => {
      selection = toggleCard(selection, card);
      resultPanel.hidden = true;
      showStatus("");
      render();
    });
    row.append(button);
  }
  cardGrid.append(row);
}

clearButton.addEventListener("click", () => {
  selection = { hole: [], board: [] };
  resultPanel.hidden = true;
  showStatus("");
  render();
});

runButton.addEventListener("click", async () => {
  if (!canRun(selection) || running) return;
  const n = Number(simulationCount.value);
  if (!Number.isInteger(n) || n < 1 || n > 100_000) {
    showStatus("Simulations must be a whole number from 1 to 100,000.", true);
    simulationCount.focus();
    return;
  }

  running = true;
  resultPanel.hidden = true;
  showStatus("Calculating equity…");
  render();
  try {
    const response = await fetch("/api/equity", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ ...selection, n }),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(typeof data.detail === "string" ? data.detail : "The request could not be completed.");
    showResult(data);
    showStatus("");
  } catch (error) {
    showStatus(error instanceof TypeError ? "Could not reach the server. Check the connection and try again." : error.message, true);
  } finally {
    running = false;
    render();
  }
});

render();
