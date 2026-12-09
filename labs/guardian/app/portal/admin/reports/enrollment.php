<?php
$rows = $pdo->query('SELECT c.course_code,c.course_name,COUNT(e.user_id) AS enrolled FROM courses c LEFT JOIN enrollments e ON e.course_id=c.course_id GROUP BY c.course_id ORDER BY c.course_code')->fetchAll();
echo '<h2>Enrollment Summary</h2><table><thead><tr><th>Course</th><th>Name</th><th>Students</th></tr></thead><tbody>';
foreach ($rows as $row) {
    echo '<tr><td>'.e($row['course_code']).'</td><td>'.e($row['course_name']).'</td><td>'.e($row['enrolled']).'</td></tr>';
}
echo '</tbody></table>';
