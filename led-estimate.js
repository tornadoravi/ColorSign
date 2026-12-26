const ledBoardRate = 1300;
const feetDimension = String.raw`(\d+(?:\.\d{1,2})?)\s*(?:ft\.?|feet|foot|['’′]|அடி)?`;
const boardSize = new RegExp(`^${feetDimension}\\s*(?:[x×*]|by)\\s*${feetDimension}$`, "i");

function ledBoardEstimate(size, quantity, language) {
  const tamil = language === "ta";
  const dimensions = size.trim().match(boardSize);
  if (!dimensions || !Number(dimensions[1]) || !Number(dimensions[2])) {
    return { error: tamil
      ? "அகலம் × உயரத்தை அடியில் உள்ளிடவும் (எ.கா. 8 × 4 அடி)."
      : "Enter width × height in feet (e.g. 8 × 4 ft) for an estimate." };
  }
  const count = quantity.trim() || "1";
  if (!/^\d+$/.test(count) || Number(count) < 1) {
    return { error: tamil ? "பலகைகளின் எண்ணிக்கையை முழு எண்ணாக உள்ளிடவும்." : "Enter a whole number of boards, starting at 1." };
  }

  // Calculate with hundredths of a foot so fractional sizes don't accumulate rounding errors.
  const width = Number(dimensions[1]);
  const height = Number(dimensions[2]);
  const areaUnits = Math.round(width * 100) * Math.round(height * 100);
  const amountUnits = areaUnits * Number(count) * ledBoardRate;
  if (!Number.isSafeInteger(amountUnits)) {
    return { error: tamil ? "அளவையும் எண்ணிக்கையையும் சரிபார்க்கவும்." : "Check the dimensions and board quantity." };
  }
  const area = (areaUnits / 10000).toLocaleString("en-IN", { maximumFractionDigits: 4 });
  const amount = amountUnits / 10000;
  const total = "₹" + amount.toLocaleString("en-IN", { minimumFractionDigits: Number.isInteger(amount) ? 0 : 2 });
  const rate = "₹" + ledBoardRate.toLocaleString("en-IN");
  const boards = Number(count);
  const multiplier = boards === 1 ? "" : ` × ${boards} ${tamil ? "பலகைகள்" : "boards"}`;
  const message = tamil ? [
    `LED எழுத்துப் பலகை · தோராயமான விலை: ${total}`,
    `${width} அடி × ${height} அடி = ${area} சதுர அடி`,
    `${area} சதுர அடி × ${rate}/சதுர அடி${multiplier} = ${total}`,
    "போக்குவரத்து, ஸ்டீல் ஆங்கிள் மற்றும் சாரக்கட்டு செலவுகள் இதில் சேர்க்கப்படவில்லை.",
    "இடத்தின் விவரங்களைப் பரிசீலித்த பின் இறுதி விலையை உறுதி செய்வோம்.",
  ] : [
    `LED letter board · Estimated cost: ${total}`,
    `${width} ft × ${height} ft = ${area} sq ft`,
    `${area} sq ft × ${rate}/sq ft${multiplier} = ${total}`,
    "Not included: transport, steel angles and scaffolding.",
    "Final price subject to review of the site details.",
  ];
  return { message: message.join("\n") };
}

if (typeof module !== "undefined") module.exports = ledBoardEstimate;
