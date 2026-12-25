UPDATE version SET cacti='1.2.26';
UPDATE settings SET value='0' WHERE name='auth_method';
UPDATE user_auth SET password='$2y$10$PppGg8LZGS/.cJkj0UnO5.Dde..zw1yW4gLQT5PLasBktLFY6NN4i', enabled='on' WHERE username='admin';
FLUSH PRIVILEGES;
