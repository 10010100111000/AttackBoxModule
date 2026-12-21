document.addEventListener('DOMContentLoaded', function () {
  var form = document.getElementById('profile-form');
  var alertBox = document.getElementById('profile-alert');
  if (!form) return;
  form.addEventListener('submit', function (e) {
    e.preventDefault();
    var body = new URLSearchParams(new FormData(form));
    fetch('./profile_update.php', {
      method: 'POST',
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
      body: body.toString()
    })
      .then(function (resp) { return resp.json(); })
      .then(function (data) {
        if (data.error) {
          alertBox.className = 'alert alert-danger';
          alertBox.textContent = data.error;
        } else {
          alertBox.className = 'alert alert-success';
          alertBox.textContent = 'Profile updated successfully.';
        }
        alertBox.style.display = 'block';
      });
  });
});
