const puppeteer = require("puppeteer");

function formatHTML(order) {
  const rows = order.items.map((item) => {
    return "<tr>" +
      "<th scope=\"col\">" + item.title + "</th>" +
      "<th scope=\"col\" id=\"cart-total\">" + parseFloat(item.price).toFixed(2) + "</th>" +
      "<th scope=\"col\">" + item.amount + "</th>" +
      "</tr>";
  }).join("");

  const total = order.items.reduce((sum, item) => {
    return sum + (parseFloat(item.price) * parseInt(item.amount, 10));
  }, 0);

  return "<!doctype html><html><head><meta charset=\"utf-8\">" +
    "<title>Purchase Order</title>" +
    "<style>body{font-family:Arial,sans-serif;padding:32px;color:#222}" +
    "h1{font-size:24px}table{width:100%;border-collapse:collapse;margin-top:24px}" +
    "th,td{border-bottom:1px solid #ddd;padding:12px;text-align:left}" +
    ".total{text-align:right;font-weight:bold;margin-top:24px}</style>" +
    "</head><body><h1>Stocker Purchase Order</h1>" +
    "<p>Order reference: " + order.id + "</p>" +
    "<table><thead><tr><th>Item</th><th>Price</th><th>Quantity</th></tr></thead>" +
    "<tbody>" + rows + "</tbody></table>" +
    "<p class=\"total\">Total: £" + total.toFixed(2) + "</p>" +
    "</body></html>";
}

async function generatePDF(order) {
  const browser = await puppeteer.launch({
    headless: true,
    args: [
      "--no-sandbox",
      "--disable-setuid-sandbox",
      "--allow-file-access-from-files",
      "--disable-dev-shm-usage"
    ]
  });

  try {
    const page = await browser.newPage();
    await page.setViewport({ width: 1280, height: 1600 });
    await page.setContent(formatHTML(order), { waitUntil: "networkidle0" });
    return await page.pdf({
      format: "A4",
      printBackground: true,
      preferCSSPageSize: true
    });
  } finally {
    await browser.close();
  }
}

module.exports = { generatePDF, formatHTML };
