<?php
$rows = $pdo->query('SELECT u.full_name,c.course_code,g.assessment,g.score,g.max_score FROM grades g JOIN users u ON u.user_id=g.student_id JOIN courses c ON c.course_id=g.course_id ORDER BY g.graded_at DESC LIMIT 20')->fetchAll();
echo '<h2>Academic Performance</h2><table><thead><tr><th>Student</th><th>Course</th><th>Assessment</th><th>Score</th></tr></thead><tbody>';
foreach ($rows as $row) {
    echo '<tr><td>'.e($row['full_name']).'</td><td>'.e($row['course_code']).'</td><td>'.e($row['assessment']).'</td><td>'.e($row['score']).' / '.e($row['max_score']).'</td></tr>';
}
echo '</tbody></table>';
