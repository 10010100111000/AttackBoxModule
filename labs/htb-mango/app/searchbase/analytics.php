<!doctype html>
<html lang="en">
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Mango Analytics</title>
    <link rel="stylesheet" href="/assets/searchbase.css">
</head>
<body class="analytics-page">
    <header class="analytics-toolbar">
        <div class="tool-group">
            <span>◉ <small>Connect</small></span>
            <span>▱ <small>Open</small></span>
            <span>▣ <small>Save</small></span>
            <span>⇧ <small>Export</small></span>
        </div>
        <div class="tool-group">
            <span>▦ <small>Grid</small></span>
            <span>▥ <small>Charts</small></span>
        </div>
        <div class="tool-group tool-right">
            <span>▧ <small>Format</small></span>
            <span>⚙ <small>Options</small></span>
            <span>☷ <small>Fields</small></span>
            <span>⛶ <small>Fullscreen</small></span>
        </div>
    </header>
    <main class="pivot-wrap">
        <section class="pivot-grid">
            <table>
                <thead>
                    <tr><th></th><th>STATES</th><th>YEAR</th><th>1977</th><th>1978</th><th>1979</th><th>1980</th><th>1981</th><th>1982</th><th>1983</th></tr>
                    <tr><th>1</th><th>CITY</th><th></th><th>2</th><th>3</th><th>4</th><th>5</th><th>6</th><th>7</th><th>8</th></tr>
                </thead>
                <tbody>
                    <tr><td>3</td><td>▸ Arizona</td><td></td><td>339.7</td><td>265.6</td><td>313.5</td><td>292.7</td><td>268.2</td><td>278.2</td><td>281.4</td></tr>
                    <tr><td>4</td><td>▸ Colorado</td><td></td><td>374</td><td>293.5</td><td>332.5</td><td>309.2</td><td>288.9</td><td>300.6</td><td>302.1</td></tr>
                    <tr><td>5</td><td>▸ Florida</td><td></td><td>279.75</td><td>254.5</td><td>239</td><td>239.075</td><td>226.5</td><td>232.025</td><td>237.1</td></tr>
                    <tr><td>6</td><td>▸ Georgia</td><td></td><td>294</td><td>262.7</td><td>241.8</td><td>230.2</td><td>221.8</td><td>226</td><td>231.4</td></tr>
                    <tr><td>7</td><td>▸ Missouri-Illinois</td><td></td><td>344.6</td><td>327.8</td><td>305</td><td>276.7</td><td>248</td><td>249.3</td><td>251.1</td></tr>
                    <tr><td>8</td><td>▸ Nevada</td><td></td><td>341.8</td><td>268.3</td><td>335.1</td><td>303.7</td><td>255.6</td><td>255.6</td><td>260.2</td></tr>
                    <tr><td>9</td><td>▸ New York-New Jersey-Pennsylvania</td><td></td><td>254.1</td><td>219.5</td><td>220.1</td><td>210.3</td><td>201.1</td><td>211.2</td><td>217.3</td></tr>
                    <tr><td>10</td><td>▸ North Carolina-South Carolina</td><td></td><td>263.2</td><td>246.3</td><td>238.4</td><td>233.1</td><td>228.2</td><td>234.1</td><td>241.5</td></tr>
                    <tr><td>11</td><td>▸ Oregon-Washington</td><td></td><td>320</td><td>320</td><td>318.1</td><td>305.4</td><td>290.2</td><td>286.5</td><td>279.4</td></tr>
                </tbody>
            </table>
        </section>
        <section class="pivot-controls">
            <select aria-label="Measure"><option>Average of Startup Density</option></select>
            <select aria-label="Year"><option>1978</option><option>1979</option><option>1980</option></select>
            <span>States ⚙</span><span>City ⚙</span><span>Year ⚙</span>
        </section>
        <section class="chart-area">
            <svg viewBox="0 0 900 380" role="img" aria-label="Startup density by state pie chart">
                <g transform="translate(450 185)">
                    <path d="M0 0 L0 -145 A145 145 0 0 1 90 -113 Z" fill="#e92738"/>
                    <path d="M0 0 L90 -113 A145 145 0 0 1 137 -46 Z" fill="#4c91c7"/>
                    <path d="M0 0 L137 -46 A145 145 0 0 1 128 68 Z" fill="#f39a18"/>
                    <path d="M0 0 L128 68 A145 145 0 0 1 20 144 Z" fill="#52b95d"/>
                    <path d="M0 0 L20 144 A145 145 0 0 1 -100 105 Z" fill="#d9429c"/>
                    <path d="M0 0 L-100 105 A145 145 0 0 1 -145 10 Z" fill="#54b7aa"/>
                    <path d="M0 0 L-145 10 A145 145 0 0 1 -105 -100 Z" fill="#a66acb"/>
                    <path d="M0 0 L-105 -100 A145 145 0 0 1 -35 -141 Z" fill="#e9bf16"/>
                    <path d="M0 0 L-35 -141 A145 145 0 0 1 0 -145 Z" fill="#25b7d1"/>
                </g>
                <g fill="#444" font-size="13">
                    <text x="450" y="20" text-anchor="middle">Arizona (265.6)</text>
                    <text x="650" y="110">Colorado (293.5)</text>
                    <text x="640" y="260">Florida (254.5)</text>
                    <text x="450" y="360" text-anchor="middle">Georgia (262.7)</text>
                    <text x="190" y="290">Missouri-Illinois (327.8)</text>
                    <text x="90" y="190">Nevada (268.3)</text>
                    <text x="135" y="70">New York-New Jersey-Pennsylvania (219.5)</text>
                    <text x="340" y="30">North Carolina-South Carolina (246.3)</text>
                </g>
            </svg>
        </section>
        <footer class="chart-legend">● Arizona　● Colorado　● Florida　● Georgia　● Missouri-Illinois　● Nevada　● New York-New Jersey-Pennsylvania　● North Carolina-South Carolina　● Oregon-Washington</footer>
    </main>
</body>
</html>
