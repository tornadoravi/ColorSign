const test = require("node:test");
const assert = require("node:assert/strict");
const ledBoardEstimate = require("../led-estimate.js");

test("an 8 by 4 foot LED board includes the rate, estimate and all exclusions", () => {
  for (const size of ["8x4 feet", "8 × 4", "8 ft by 4 ft", "8' X 4'"]) {
    const { message } = ledBoardEstimate(size, "", "en");
    assert.match(message, /8 ft × 4 ft = 32 sq ft/);
    assert.match(message, /32 sq ft × ₹1,300\/sq ft = ₹41,600/);
    assert.match(message, /Not included: transport, steel angles and scaffolding/);
    assert.match(message, /Final price subject to review/);
  }
});

test("Tamil estimates multiply by quantity once and keep per-board area", () => {
  const { message } = ledBoardEstimate("8 அடி × 4 அடி", "3", "ta");
  assert.match(message, /32 சதுர அடி × ₹1,300\/சதுர அடி × 3 பலகைகள் = ₹1,24,800/);
  assert.match(message, /போக்குவரத்து, ஸ்டீல் ஆங்கிள் மற்றும் சாரக்கட்டு செலவுகள் இதில் சேர்க்கப்படவில்லை/);
});

test("fractional feet are priced before rounding the area", () => {
  assert.match(ledBoardEstimate("8.5 × 4.25 ft", "1", "en").message, /36.125 sq ft × ₹1,300\/sq ft = ₹46,962.50/);
});

test("invalid dimensions and quantities never produce a price", () => {
  for (const size of ["", "8 ft", "0 × 4", "-8x4", "8x4 inches", "8 ft × 4 m", "8x4x2", "8 × 4.125", "8x4 or 10x4"]) {
    assert.ok(ledBoardEstimate(size, "1", "en").error, size);
  }
  for (const count of ["0", "-1", "1.5", "two", "1e3", "9007199254740992"]) {
    assert.ok(ledBoardEstimate("8x4 ft", count, "ta").error, count);
  }
});
