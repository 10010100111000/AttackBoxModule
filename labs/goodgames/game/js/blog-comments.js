/* Reader comments on the stock Game Warrior article.
   Real records are supplied by Flask/SQLite, never hard-coded success text. */
(function () {
  const list = document.getElementById('reader-comments');
  if (!list) return;
  const empty = document.getElementById('reader-comments-empty');
  const feedback = document.getElementById('reader-comment-feedback');
  if (new URLSearchParams(window.location.search).has('posted')) {
    feedback.textContent = 'Your comment has been published.';
  }
  fetch('/blog/comments', {credentials: 'same-origin'})
    .then(response => {
      if (!response.ok) throw new Error('Comments could not be loaded');
      return response.json();
    })
    .then(data => {
      const rows = data.comments || [];
      empty.hidden = rows.length > 0;
      rows.forEach(item => {
        const li = document.createElement('li');
        const card = document.createElement('div');
        card.className = 'comment';
        const body = document.createElement('div');
        body.className = 'comment-content';
        const title = document.createElement('h5');
        title.textContent = item.name + ' — ' + item.subject;
        const date = document.createElement('span');
        date.textContent = ' ' + item.created_at + ' UTC';
        title.append(date);
        const message = document.createElement('p');
        message.textContent = item.message;
        body.append(title, message);
        card.append(body);
        li.append(card);
        list.append(li);
      });
    })
    .catch(() => { empty.textContent = 'Comments are temporarily unavailable.'; });
})();
