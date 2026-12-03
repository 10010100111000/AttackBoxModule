CREATE TABLE SocialNetwork_socialmessage (
  id int NOT NULL AUTO_INCREMENT,
  date datetime(6) NOT NULL,
  text longtext NOT NULL,
  is_read tinyint(1) NOT NULL DEFAULT 0,
  recipient_id bigint NOT NULL,
  sender_id bigint NOT NULL,
  PRIMARY KEY (id),
  KEY message_recipient_idx (recipient_id),
  KEY message_sender_idx (sender_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;
INSERT INTO SocialNetwork_socialmessage (id,date,text,is_read,recipient_id,sender_id) VALUES
(1,'2024-12-29 00:46:23.445332','Good to know. Thanks!',1,6,17),
(2,'2024-12-29 00:47:02.114200','I will review the database schema tomorrow.',0,17,6);
