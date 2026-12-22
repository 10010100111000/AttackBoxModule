const puppeteer = require("puppeteer");

function formatHTML(order) {
  const rows = order.items.map(item =>
    "<tr><td><div class=\"item-title\">" + item.title + "</div></td>" +
    "<td id=\"cart-total\">" + parseFloat(item.price).toFixed(2) + "</td>" +
    "<td>" + item.amount + "</td></tr>"
  ).join("");
  const total = order.items.reduce((sum, item) =>
    sum + (parseFloat(item.price) * parseInt(item.amount, 10)), 0);
  return "<!doctype html><html><head><meta charset=\"utf-8\"><title>Purchase Order</title>" +
    "<style>body{font-family:Arial,sans-serif;padding:32px;color:#222}table{width:100%;border-collapse:collapse}" +
    "th,td{border-bottom:1px solid #ddd;padding:12px;text-align:left;vertical-align:top}" +
    ".item-title{min-height:20px}.total{text-align:right}</style>" +
    "</head><body><h1>Stocker Purchase Order</h1><p>Order reference: " + order.id + "</p>" +
    "<table><thead><tr><th>Item</th><th>Price</th><th>Quantity</th></tr></thead><tbody>" +
    rows + "</tbody></table><p class=\"total\">Total: £" + total.toFixed(2) + "</p></body></html>";
}

async function generatePDF(order) {
  const browser = await puppeteer.launch({
    headless: true,
    args: ["--no-sandbox", "--disable-setuid-sandbox", "--allow-file-access-from-files", "--disable-web-security", "--disable-dev-shm-usage"]
  });
  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1280, height: 1600 });
    await page.setContent(formatHTML(order), { waitUntil: "networkidle0" });
    await page.waitForTimeout(1500);
    return await page.pdf({ format: "A4", printBackground: true, preferCSSPageSize: true });
  } finally {
    await browser.close();
  }
}
module.exports = { generatePDF, formatHTML };
