export const RANKS = "AKQJT98765432";
export const SUITS = ["s", "h", "d", "c"];

export function displayRank(rank) {
  return rank === "T" ? "10" : rank;
}

export function toggleCard(selection, card) {
  const hole = [...selection.hole];
  const board = [...selection.board];
  const holeIndex = hole.indexOf(card);
  const boardIndex = board.indexOf(card);

  if (holeIndex !== -1) {
    hole.splice(holeIndex, 1);
  } else if (boardIndex !== -1) {
    board.splice(boardIndex, 1);
  } else if (hole.length < 2) {
    hole.push(card);
  } else if (board.length < 5) {
    board.push(card);
  }

  return { hole, board };
}

export function canRun(selection) {
  return selection.hole.length === 2 && [0, 3, 4, 5].includes(selection.board.length);
}

function percent(value) {
  return `${(value * 100).toFixed(1)}%`;
}

export function formatResult(result) {
  const { wins, ties, losses, total, equity, method, std_error } = result;
  const exact = method === "exact";

  return {
    wins: percent(wins / total),
    ties: percent(ties / total),
    losses: percent(losses / total),
    equity: percent(equity),
    margin: exact ? null : `±${percent(1.96 * std_error)}`,
    method: exact ? "Exact enumeration" : "Monte Carlo simulation",
    cases: `${total.toLocaleString()} ${exact ? "cases" : "simulations"}`,
  };
}
