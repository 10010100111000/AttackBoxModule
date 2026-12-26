# Shoppy source and third-party notices

## Original Shoppy static assets

The following files are reused from [TomerSitton/CTFs](https://github.com/TomerSitton/CTFs/tree/aee6151d6312295074f35f04f45f1121300198ef/HackTheBox/Shoppy/shoppy.ttp), at commit `aee6151d6312295074f35f04f45f1121300198ef`. They are included with permission from the repository owner:

- `main.js`: original Shoppy wait-page behavior (preloader, layout initialization, Parallax startup, and 2030-10-31 countdown rendering).
- `jquery.js`: jQuery 1.10.2. Copyright 2005, 2013 jQuery Foundation, Inc. and other contributors. MIT license; the original copyright/license header is retained in the file.
- `plugins.js`: jQuery/Zepto Parallax plugin by Matthew Wagerfield (2014), MIT license; the original license header is retained in the file.
- `jquery.countdown.min.js`: Countdown plugin by Robert Fleischmann (2012), MIT license. The upstream minified file has no embedded license banner, so the applicable notice is reproduced below.

The source repository's `scripts.txt` records these four browser assets as the original Shoppy page's JavaScript resources.

### Countdown plugin MIT license

Copyright (c) 2012 Robert Fleischmann

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Imminent wait-page template asset

The original Shoppy wait page uses the **Imminent** coming-soon template by ThemeWagon. The following asset is reused from [technext/Imminent](https://github.com/technext/Imminent), fixed at commit `a4291f81e37f31e4796c302cd011cc1ec5de5213`:

- `public/images/background.jpg`: copied byte-for-byte from `images/background.jpg`, source Git blob SHA `29125ea642eed9ddc23932d400f59081aca744a4`.
- The wait-page layout declarations in `public/css/shoppy.css` are adapted from the template's `css/style.css`; the entire template stylesheet is not copied.
- The original template's `Theme by ThemeWagon` attribution link is retained visibly on the Shoppy wait page. See the [Imminent template](https://github.com/technext/Imminent) and [ThemeWagon license terms](https://themewagon.com/license/). The free-theme terms allow personal and commercial use; attribution removal is subject to the specific author terms.

This is a separate source from TomerSitton/CTFs. The permission granted for TomerSitton/CTFs does not extend to this template; the template asset is used under its own published free-theme terms and its attribution is retained.

## Reconstruction boundary

The referenced Shoppy directory contains these browser-side JavaScript assets and reconnaissance notes, but does not contain the original Shoppy backend application, HTML document, or stylesheet. The Express/Mongoose application and the EJS/CSS files in this Lab remain a TTP reconstruction based on the available machine evidence; they are not represented as upstream Shoppy source code.
