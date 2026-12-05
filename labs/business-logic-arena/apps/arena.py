from flask import Flask, render_template_string

PAGE = """<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Business Logic Arena</title><style>
*{box-sizing:border-box}body{margin:0;background:#f4f7f4;color:#17231d;font:15px/1.6 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:980px;margin:8vh auto;padding:24px}.hero,.site{background:white;border:1px solid #dce5df;border-radius:16px;padding:26px;margin-bottom:18px}
.kicker{font-size:12px;font-weight:800;letter-spacing:1.4px;color:#176b4b;text-transform:uppercase}
h1{font-size:38px;line-height:1.1;margin:10px 0}h2{font-size:20px;margin:0 0 6px}p{color:#65736d}.site a{color:#176b4b;font-weight:700;text-decoration:none}
.tag{display:inline-block;padding:4px 9px;border-radius:30px;background:#e8f3ec;color:#176b4b;font-size:12px}
</style></head><body><main><section class="hero"><div class="kicker">TryToPwn · Web training collection</div><h1>Business Logic Arena</h1>
<p>A collection of independent business applications. Explore the ordinary workflows, understand the rules they are meant to enforce, and test whether the application follows those rules.</p></section>
<section class="site"><span class="tag">Available</span><h2><a href="http://market.ttp.test:8000/">MarketHub — Creator Marketplace</a></h2>
<p>Articles, shopping cart, wallet checkout, merchant billing, fee offers and gift cards.</p></section>
<section class="site"><span class="tag">Available</span><h2><a href="http://dine.ttp.test:8000/">Market Street Kitchen — Restaurant Ordering</a></h2>
<p>Restaurant menu, item customisation, orders, local payment settlement and loyalty rewards.</p></section>
</main></body></html>"""


def create_app():
    app = Flask("business_logic_arena")
    @app.get("/")
    def index():
        return render_template_string(PAGE)
    @app.get("/healthz")
    def healthz():
        return "ok", 200, {"Content-Type": "text/plain; charset=utf-8"}
    return app
