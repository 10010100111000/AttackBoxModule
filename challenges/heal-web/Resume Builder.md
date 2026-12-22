---
category: Web Security
tags:
  - Web
  - Path Traversal
  - Information Disclosure
  - Credential Auditing
  - File Upload
summary: A resume export feature connects several internal services. Review its file handling, credential boundaries, and extension management.
level: medium
lab: heal
---

# Resume Builder

Heal provides an online resume editor and a feedback survey for job seekers. The platform recently brought its frontend, API, and survey administration service together. The maintainers want an assessment of the boundaries between these components.

Start at `http://heal.ttp` and map the hostname to the target address. Use the application as an ordinary user, investigate its export workflow, and recover the Web Flag.

~~~hint
id: heal-web-hint-1
title: Follow the browser
content: Inspect the requests made by the frontend and the assets it downloads. The browser may reveal more than the rendered page.
~~~

~~~hint
id: heal-web-hint-2
title: Export a normal resume
content: Generate a document first, then review how the API handles the filename when returning that document.
~~~

~~~hint
id: heal-web-hint-3
title: Follow the recovered account
content: The platform also operates a survey administration service. Check whether the recovered account material is accepted there.
~~~

~~~hint
id: heal-web-hint-4
title: Inspect installed extensions
content: Review the survey service's plugin installation flow and where the uploaded extension files are stored.
~~~

~~~quiz
title: Web Flag
kind: flag
prompt: |
  Submit the Web Flag recovered from the application.
answer: "TTP{m7q2v5k3n6x4p2ra}"
match: trim
~~~
