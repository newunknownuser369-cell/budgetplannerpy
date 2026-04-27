from flask import Flask, request, jsonify, session
import json

app = Flask(__name__)
app.secret_key = "budget_planner_secret_key"

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8"/>
<meta name="viewport" content="width=device-width, initial-scale=1.0"/>
<title>Budget Planner</title>
<style>
  @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@300;400;500;600;700&family=Space+Mono:wght@400;700&display=swap');

  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

  :root {
    --bg: #0d1117;
    --surface: #161b27;
    --card: #1c2333;
    --card2: #111827;
    --border: #2a3345;
    --text: #e6edf3;
    --muted: #7d8fa8;
    --cyan: #22d3ee;
    --cyan-dim: #0e7490;
    --green: #4ade80;
    --yellow: #facc15;
    --red: #f87171;
    --blue: #60a5fa;
    --radius: 12px;
  }

  body {
    font-family: 'DM Sans', sans-serif;
    background: var(--bg);
    color: var(--text);
    min-height: 100vh;
  }

  header {
    background: var(--surface);
    border-bottom: 1px solid var(--border);
    padding: 16px 32px;
    display: flex;
    align-items: center;
    gap: 12px;
    position: sticky;
    top: 0;
    z-index: 100;
  }

  header .icon { font-size: 22px; }
  header h1 { font-size: 20px; font-weight: 700; letter-spacing: -0.3px; }

  main {
    max-width: 900px;
    margin: 0 auto;
    padding: 32px 16px;
    display: flex;
    flex-direction: column;
    gap: 24px;
  }

  .section {
    background: var(--surface);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 28px;
  }

  .section-label {
    font-family: 'Space Mono', monospace;
    font-size: 11px;
    letter-spacing: 2px;
    color: var(--muted);
    text-transform: uppercase;
    margin-bottom: 20px;
  }

  label {
    font-size: 13px;
    color: var(--muted);
    display: block;
    margin-bottom: 8px;
  }

  input, select {
    background: var(--card2);
    border: 1px solid var(--border);
    color: var(--text);
    border-radius: 8px;
    padding: 12px 14px;
    font-family: 'DM Sans', sans-serif;
    font-size: 15px;
    width: 100%;
    outline: none;
    transition: border-color 0.2s;
  }

  input:focus, select:focus { border-color: var(--cyan); }

  .btn {
    background: var(--cyan);
    color: #0d1117;
    border: none;
    border-radius: 8px;
    padding: 12px 22px;
    font-family: 'DM Sans', sans-serif;
    font-size: 14px;
    font-weight: 700;
    cursor: pointer;
    transition: opacity 0.2s;
    white-space: nowrap;
  }

  .btn:hover { opacity: 0.85; }

  /* Income row */
  .income-row {
    display: flex;
    gap: 12px;
    align-items: flex-end;
  }

  .income-row .input-wrap { flex: 1; }

  .income-total {
    font-family: 'Space Mono', monospace;
    font-size: 22px;
    font-weight: 700;
    color: var(--cyan);
    white-space: nowrap;
    padding-bottom: 10px;
  }

  /* Budget split cards */
  .split-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 12px;
    margin-top: 20px;
  }

  .split-card {
    background: var(--card2);
    border-radius: 10px;
    padding: 18px;
    text-align: center;
  }

  .split-card .split-label { font-size: 12px; color: var(--muted); margin-bottom: 8px; }
  .split-card .split-amt {
    font-family: 'Space Mono', monospace;
    font-size: 20px;
    font-weight: 700;
    color: var(--cyan);
  }

  /* Budget inputs */
  .budget-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 16px;
    margin-bottom: 20px;
  }

  /* Expense row */
  .expense-row {
    display: grid;
    grid-template-columns: 1fr 1fr 1fr auto;
    gap: 12px;
    align-items: flex-end;
  }

  /* Tracker */
  .tracker-grid {
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    gap: 14px;
  }

  .tracker-card {
    background: var(--card2);
    border-radius: 10px;
    padding: 18px;
  }

  .tracker-title { font-size: 15px; font-weight: 700; margin-bottom: 4px; }
  .tracker-title.need { color: var(--green); }
  .tracker-title.want { color: var(--blue); }
  .tracker-title.save { color: var(--yellow); }

  .tracker-pct { font-size: 12px; color: var(--muted); margin-bottom: 14px; }

  .progress-bar {
    height: 5px;
    background: var(--border);
    border-radius: 99px;
    margin-bottom: 14px;
    overflow: hidden;
  }

  .progress-fill {
    height: 100%;
    border-radius: 99px;
    transition: width 0.4s;
  }

  .fill-need { background: var(--green); }
  .fill-want { background: var(--blue); }
  .fill-save { background: var(--yellow); }

  .tracker-row {
    display: flex;
    justify-content: space-between;
    font-size: 13px;
    color: var(--muted);
  }

  .tracker-row span { font-weight: 600; color: var(--text); }

  /* Expense list */
  .expense-category { margin-bottom: 22px; }

  .cat-title {
    font-family: 'Space Mono', monospace;
    font-size: 11px;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    padding-bottom: 8px;
    margin-bottom: 10px;
    border-bottom: 1px solid var(--border);
  }

  .cat-title.need { color: var(--green); }
  .cat-title.want { color: var(--blue); }
  .cat-title.save { color: var(--yellow); }

  .expense-item {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 10px 0;
    border-bottom: 1px solid var(--border);
    font-size: 14px;
  }

  .expense-item:last-child { border-bottom: none; }

  .del-btn {
    background: none;
    border: none;
    color: var(--muted);
    cursor: pointer;
    font-size: 16px;
    padding: 2px 6px;
    border-radius: 4px;
    transition: color 0.2s;
  }

  .del-btn:hover { color: var(--red); }

  .empty-msg { color: var(--muted); font-size: 14px; padding: 8px 0; }

  .amt-text {
    font-family: 'Space Mono', monospace;
    font-size: 13px;
    color: var(--cyan);
  }

  @media (max-width: 640px) {
    .split-grid, .budget-grid, .tracker-grid { grid-template-columns: 1fr; }
    .expense-row { grid-template-columns: 1fr 1fr; }
    .expense-row .btn { grid-column: span 2; }
  }
</style>
</head>
<body>

<header>
  <span class="icon">📊</span>
  <h1>Budget Planner</h1>
</header>

<main>

  <!-- INCOME -->
  <div class="section">
    <div class="section-label">Income</div>
    <label>Monthly income (₹)</label>
    <div class="income-row">
      <div class="input-wrap">
        <input type="number" id="incomeInput" placeholder="0" value="0"/>
      </div>
      <button class="btn" onclick="updateIncome()">Update</button>
      <div class="income-total" id="incomeTotal">₹0</div>
    </div>
    <div class="split-grid">
      <div class="split-card">
        <div class="split-label">Need (50%)</div>
        <div class="split-amt" id="splitNeed">₹0</div>
      </div>
      <div class="split-card">
        <div class="split-label">Want (30%)</div>
        <div class="split-amt" id="splitWant">₹0</div>
      </div>
      <div class="split-card">
        <div class="split-label">Save (20%)</div>
        <div class="split-amt" id="splitSave">₹0</div>
      </div>
    </div>
  </div>

  <!-- SET BUDGETS -->
  <div class="section">
    <div class="section-label">Set Budgets</div>
    <div class="budget-grid">
      <div>
        <label>Need (₹)</label>
        <input type="number" id="budgetNeed" value="0"/>
      </div>
      <div>
        <label>Want (₹)</label>
        <input type="number" id="budgetWant" value="0"/>
      </div>
      <div>
        <label>Save (₹)</label>
        <input type="number" id="budgetSave" value="0"/>
      </div>
    </div>
    <button class="btn" onclick="saveBudgets()">Save Budgets</button>
  </div>

  <!-- ADD EXPENSE -->
  <div class="section">
    <div class="section-label">Add Expense</div>
    <div class="expense-row">
      <div>
        <label>Expense name</label>
        <input type="text" id="expName" placeholder="e.g. Rent, Netflix..."/>
      </div>
      <div>
        <label>Amount (₹)</label>
        <input type="number" id="expAmount" placeholder="e.g. 5000"/>
      </div>
      <div>
        <label>Category</label>
        <select id="expCategory">
          <option value="need">Need</option>
          <option value="want">Want</option>
          <option value="save">Save</option>
        </select>
      </div>
      <button class="btn" onclick="addExpense()">+ Add</button>
    </div>
  </div>

  <!-- BUDGET TRACKER -->
  <div class="section">
    <div class="section-label">Budget Tracker</div>
    <div class="tracker-grid">
      <div class="tracker-card">
        <div class="tracker-title need">Need</div>
        <div class="tracker-pct" id="needPct">0% of budget used</div>
        <div class="progress-bar"><div class="progress-fill fill-need" id="needBar" style="width:0%"></div></div>
        <div class="tracker-row">Spent: <span id="needSpent">₹0</span> &nbsp;&nbsp; Left: <span id="needLeft">₹0</span></div>
      </div>
      <div class="tracker-card">
        <div class="tracker-title want">Want</div>
        <div class="tracker-pct" id="wantPct">0% of budget used</div>
        <div class="progress-bar"><div class="progress-fill fill-want" id="wantBar" style="width:0%"></div></div>
        <div class="tracker-row">Spent: <span id="wantSpent">₹0</span> &nbsp;&nbsp; Left: <span id="wantLeft">₹0</span></div>
      </div>
      <div class="tracker-card">
        <div class="tracker-title save">Save</div>
        <div class="tracker-pct" id="savePct">0% of budget used</div>
        <div class="progress-bar"><div class="progress-fill fill-save" id="saveBar" style="width:0%"></div></div>
        <div class="tracker-row">Spent: <span id="saveSpent">₹0</span> &nbsp;&nbsp; Left: <span id="saveLeft">₹0</span></div>
      </div>
    </div>
  </div>

  <!-- EXPENSE LIST -->
  <div class="section">
    <div class="section-label">Expense List</div>
    <div id="expenseList"></div>
  </div>

</main>

<script>
  let state = {
    income: 0,
    budgets: { need: 0, want: 0, save: 0 },
    expenses: []
  };

  function fmt(n) { return '₹' + Number(n).toLocaleString('en-IN'); }

  function updateIncome() {
    state.income = parseFloat(document.getElementById('incomeInput').value) || 0;
    document.getElementById('incomeTotal').textContent = fmt(state.income);
    document.getElementById('splitNeed').textContent = fmt(state.income * 0.5);
    document.getElementById('splitWant').textContent = fmt(state.income * 0.3);
    document.getElementById('splitSave').textContent = fmt(state.income * 0.2);
    renderTracker();
  }

  function saveBudgets() {
    state.budgets.need = parseFloat(document.getElementById('budgetNeed').value) || 0;
    state.budgets.want = parseFloat(document.getElementById('budgetWant').value) || 0;
    state.budgets.save = parseFloat(document.getElementById('budgetSave').value) || 0;
    renderTracker();
  }

  function addExpense() {
    const name = document.getElementById('expName').value.trim();
    const amount = parseFloat(document.getElementById('expAmount').value) || 0;
    const category = document.getElementById('expCategory').value;
    if (!name || !amount) return;
    state.expenses.push({ id: Date.now(), name, amount, category });
    document.getElementById('expName').value = '';
    document.getElementById('expAmount').value = '';
    renderAll();
  }

  function deleteExpense(id) {
    state.expenses = state.expenses.filter(e => e.id !== id);
    renderAll();
  }

  function renderTracker() {
    ['need', 'want', 'save'].forEach(cat => {
      const spent = state.expenses.filter(e => e.category === cat).reduce((s, e) => s + e.amount, 0);
      const budget = state.budgets[cat];
      const pct = budget > 0 ? Math.min(100, Math.round(spent / budget * 100)) : 0;
      const left = budget - spent;
      document.getElementById(cat + 'Pct').textContent = pct + '% of budget used';
      document.getElementById(cat + 'Bar').style.width = pct + '%';
      document.getElementById(cat + 'Spent').textContent = fmt(spent);
      document.getElementById(cat + 'Left').textContent = fmt(left);
    });
  }

  function renderExpenses() {
    const container = document.getElementById('expenseList');
    const cats = ['need', 'want', 'save'];
    const labels = { need: 'Need', want: 'Want', save: 'Save' };
    let html = '';
    cats.forEach(cat => {
      const items = state.expenses.filter(e => e.category === cat);
      html += `<div class="expense-category">
        <div class="cat-title ${cat}">${labels[cat]}</div>`;
      if (items.length === 0) {
        html += `<div class="empty-msg">No expenses in this category yet.</div>`;
      } else {
        items.forEach(e => {
          html += `<div class="expense-item">
            <span>${e.name}</span>
            <span class="amt-text">${fmt(e.amount)}</span>
            <button class="del-btn" onclick="deleteExpense(${e.id})">✕</button>
          </div>`;
        });
      }
      html += `</div>`;
    });
    container.innerHTML = html;
  }

  function renderAll() {
    renderTracker();
    renderExpenses();
  }

  renderAll();
</script>
</body>
</html>
"""

# In-memory store (resets on restart; use a DB for persistence)
data_store = {
    "income": 0,
    "budgets": {"need": 0, "want": 0, "save": 0},
    "expenses": []
}

@app.route("/")
def index():
    return HTML_PAGE

@app.route("/api/state", methods=["GET"])
def get_state():
    return jsonify(data_store)

@app.route("/api/income", methods=["POST"])
def set_income():
    data_store["income"] = request.json.get("income", 0)
    return jsonify({"ok": True})

@app.route("/api/budgets", methods=["POST"])
def set_budgets():
    data_store["budgets"] = request.json.get("budgets", {})
    return jsonify({"ok": True})

@app.route("/api/expenses", methods=["POST"])
def add_expense():
    exp = request.json
    exp["id"] = len(data_store["expenses"]) + 1
    data_store["expenses"].append(exp)
    return jsonify({"ok": True, "id": exp["id"]})

@app.route("/api/expenses/<int:exp_id>", methods=["DELETE"])
def delete_expense(exp_id):
    data_store["expenses"] = [e for e in data_store["expenses"] if e["id"] != exp_id]
    return jsonify({"ok": True})

if __name__ == "__main__":
    app.run(debug=True)
