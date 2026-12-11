/*
 * Extract the REAL simulate()/breakeven() functions from index.html so the
 * parity test compares the exact code that ships in the browser, not a copy.
 * Reads scenarios.json from disk, writes a JSON array of metrics to stdout.
 * Usage: node tests/parity/emit.js
 */
const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..', '..');
const html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');

function extractFn(name) {
  const start = html.indexOf('function ' + name + '(');
  if (start < 0) throw new Error('function ' + name + ' not found in index.html');
  let i = html.indexOf('{', start), depth = 0;
  for (; i < html.length; i++) {
    if (html[i] === '{') depth++;
    else if (html[i] === '}') { depth--; if (depth === 0) { i++; break; } }
  }
  return html.slice(start, i);
}

eval(extractFn('simulate'));
eval(extractFn('breakeven'));

const scenarios = JSON.parse(fs.readFileSync(path.join(__dirname, 'scenarios.json'), 'utf8'));

function toJsParams(o) {
  return {
    P: o.price ?? 600.0, down: o.down_pct ?? 30.0, X: o.years ?? 30,
    rLoan: o.loan_rate ?? 3.0, rent0: o.rent0 ?? 10.0, rentG: o.rent_growth ?? 0.0,
    invRet: o.invest_return ?? 5.0, invTax: o.invest_tax ?? 20.0,
    infl: o.inflation ?? 3.0, printSpeed: o.print_speed ?? 4.0,
    holdCost: o.holding_cost ?? 2.5, propTax: o.property_tax ?? 0.0,
    buyCostPct: o.buy_cost_pct ?? 3.5, sellCostPct: o.sell_cost_pct ?? 2.0,
    houseG: o.house_growth ?? 3.0,
  };
}

const KEYS = ['monthly_payment', 'buyer_net', 'renter_net', 'portfolio',
  'house_value', 'cashflow_year'];

const out = scenarios.map(s => {
  const p = toJsParams(s.params);
  const basis = s.basis || 'net';
  const r = simulate(p, p.houseG);
  const py = {
    name: s.name, basis,
    monthly_payment: r.M, buyer_net: r.buyerNet, renter_net: r.renterNet,
    portfolio: r.port, house_value: r.houseVal, cashflow_year: r.cfYear,
    g_star: breakeven(p, basis),
    portfolio_negative: r.portfolioNegative, shortfall: r.shortfall,
  };
  return py;
});

process.stdout.write(JSON.stringify(out));
