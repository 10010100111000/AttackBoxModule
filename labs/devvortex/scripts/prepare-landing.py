#!/usr/bin/env python3
"""Adapt a pinned upstream Esigned HTML web agency site for the public DevVortex host."""
import re
import sys
from pathlib import Path

root = Path(sys.argv[1])
pages = ("index.html", "about.html", "do.html", "portfolio.html", "contact.html")
descriptions = (
    "DevVortex creates practical digital solutions for growing businesses.",
    "We design clear websites and build reliable applications for our clients.",
    "From discovery to delivery, we keep projects focused on real user needs.",
    "Our studio combines strategy, design and engineering in every project.",
    "Explore our work and contact the team to discuss a new digital project.",
)

for page in pages:
    file = root / page
    content = file.read_text(encoding="utf-8")
    assert "Esigned" in content and 'href="contact.html"' in content, page
    content = content.replace("Esigned", "DevVortex")
    content = content.replace("demo@gmail.com", "hello@devvortex.test")
    content = content.replace("<title>DevVortex</title>", "<title>DEVVORTEX | Digital Studio</title>")
    content = content.replace(
        "https://cdnjs.cloudflare.com/ajax/libs/OwlCarousel2/2.3.4/assets/owl.carousel.min.css",
        "css/owl.carousel.min.css",
    ).replace(
        "https://cdnjs.cloudflare.com/ajax/libs/OwlCarousel2/2.3.4/owl.carousel.min.js",
        "js/owl.carousel.min.js",
    )
    content = re.sub(
        r'\s*<link href="https://fonts.googleapis.com/css\?[^"]+" rel="stylesheet">',
        "", content,
    )
    content, count = re.subn(
        r'<div class="user_option">.*?</form>\s*</div>',
        "", content, count=1, flags=re.DOTALL,
    )
    assert count == 1, (page, "missing decorative header controls")
    content = re.sub(
        r'<a href="">\s*Contact us\s*</a>',
        '<a href="contact.html">Contact us</a>', content, flags=re.IGNORECASE,
    )
    content = re.sub(
        r'<a href="">\s*Read More\s*</a>',
        '<a href="' + ("about.html" if page == "index.html" else "do.html") + '">Read More</a>',
        content, flags=re.IGNORECASE,
    )
    content = content.replace(
        '<div class="contact-form">\n                <form action="">',
        '<div class="contact-form">\n'
        '                <form action="/contact.php" method="post">\n'
        '                  <input type="hidden" name="kind" value="contact">',
    )
    for old, new in (
        ('<input type="text" placeholder="Full Name ">',
         '<input type="text" name="name" placeholder="Full Name" maxlength="120" required>'),
        ('<input type="text" placeholder="Phone Number">',
         '<input type="tel" name="phone" placeholder="Phone Number" maxlength="60">'),
        ('<input type="email" placeholder="Email Address">',
         '<input type="email" name="email" placeholder="Email Address" maxlength="254" required>'),
        ('<input type="text" placeholder="Message" class="input_message">',
         '<input type="text" name="message" placeholder="Message" class="input_message" maxlength="4000" required>'),
    ):
        content = content.replace(old, new)
    content, count = re.subn(
        r'<form action="">\s*<input type="email" placeholder="Enter your email">',
        '<form action="/contact.php" method="post">\n'
        '              <input type="hidden" name="kind" value="newsletter">\n'
        '              <input type="email" name="email" placeholder="Enter your email" maxlength="254" required>',
        content,
    )
    assert count == 1, (page, "newsletter form absent")
    content = content.replace('href=""', 'href="#" aria-disabled="true" tabindex="-1"')
    replacements = iter(descriptions * 6)
    def improve_copy(m):
        if "lorem ipsum" not in m.group(2).lower():
            return m.group(0)
        return m.group(1) + next(replacements) + m.group(3)
    content = re.sub(r'(<p\b[^>]*>)([^<]*?)(</p>)', improve_copy, content, flags=re.I | re.S)
    content = content.replace("&copy; 2020 All Rights Reserved By", "&copy; 2026 DevVortex. Template by")
    content = content.replace("</body>", """<script>
    document.querySelectorAll('a[aria-disabled="true"]').forEach(function(link) {
      link.addEventListener('click', function(e) { e.preventDefault(); });
    });
  </script></body>""")
    assert "DEVVORTEX" in content and "html.design" in content
    if page == "contact.html":
        assert "hello@devvortex.test" in content, "public contact email must reveal the company domain"
    assert 'href=""' not in content and 'action=""' not in content
    assert 'js/owl.carousel.min.js' in content
    file.write_text(content, encoding="utf-8")

for file in ("css/bootstrap.css", "css/style.css", "css/responsive.css",
             "css/owl.carousel.min.css", "js/jquery-3.4.1.min.js",
             "js/bootstrap.js", "js/owl.carousel.min.js",
             "images/hero-bg.jpg", "images/who-img.jpg"):
    assert (root / file).is_file(), file
print("Public DevVortex pages, local assets and ordinary forms prepared")
