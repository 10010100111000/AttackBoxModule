DELETE FROM appointments
WHERE appointment_date < (CURRENT_DATE - INTERVAL 365 DAY);
