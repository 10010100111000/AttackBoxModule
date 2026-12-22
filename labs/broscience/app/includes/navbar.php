<nav class="navbar">
    <a class="brand" href="/index.php">BroScience</a>
    <div class="nav-links">
        <a href="/index.php">Exercises</a>
        <?php if (isset($_SESSION['id'])): ?>
            <a href="/user.php?id=<?php echo intval($_SESSION['id']); ?>">My profile</a>
            <a href="/update_user.php">Account settings</a>
            <a href="/logout.php">Log out</a>
        <?php else: ?>
            <a href="/register.php">Register</a>
            <a href="/login.php">Log in</a>
        <?php endif; ?>
    </div>
</nav>
