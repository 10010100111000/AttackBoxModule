<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Str;

class UsageSeeder extends Seeder
{
    public function run(): void
    {
        // This well-known bcrypt hash corresponds to "password". The player
        // must obtain it through the genuine blind SQLi and crack it offline.
        $adminHash = '$2y$10$irkWuvMbCYgAzMFXgCa7MerOhNRwEw.PKNjup3puiylVKRmo3BEXC';
        if (!Hash::check('password', $adminHash)) {
            throw new \RuntimeException('Admin hash fixture failed verification');
        }

        $databaseFlagPath = '/opt/usage/flags/database.txt';
        if (!is_readable($databaseFlagPath)) {
            throw new \RuntimeException('Versioned database Flag seed is missing');
        }
        $databaseFlag = trim((string) file_get_contents($databaseFlagPath));
        if (!preg_match('/^TTP\\{[a-z2-7]{16}\\}$/', $databaseFlag)) {
            throw new \RuntimeException('Versioned database Flag seed has an invalid format');
        }

        DB::table('admin_users')->where('username', 'admin')->update([
            'name' => 'Administrator',
            'password' => $adminHash,
            // Laravel-admin's native persistent-login token column is the SQLi objective.
            'remember_token' => $databaseFlag,
            'updated_at' => now(),
        ]);

        DB::table('users')->updateOrInsert(
            ['email' => 'member@usage.trytopwn.test'],
            [
                'name' => 'Community Member',
                'password' => Hash::make(Str::random(48)),
                'created_at' => now(),
                'updated_at' => now(),
            ]
        );

        // Real editorial records for the public Daily Blogs site. These are
        // queried by the normal Laravel pages and can receive member comments.
        $articles = [
            [
                'slug' => 'organizing-your-digital-workspace',
                'title' => 'Organizing your digital workspace',
                'category' => 'Productivity',
                'author_name' => 'Daily Blogs Editorial',
                'excerpt' => 'Small habits for keeping digital notes, files and daily projects manageable.',
                'body' => "When a project grows, the small decisions about where to put files start to matter. A consistent naming convention and a short weekly tidy-up save time later.\n\nChoose a few clear folders for active work, reference material and archived projects. Keeping the number of top-level folders small makes it easier to find what you need.\n\nA useful workspace is not the one with the most tools. It is the one where everyone can find yesterday's work without asking for directions.",
                'published_at' => now()->subDays(18),
            ],
            [
                'slug' => 'practical-notes-for-remote-teams',
                'title' => 'Practical notes for remote teams',
                'category' => 'Work',
                'author_name' => 'Maya Chen',
                'excerpt' => 'How written updates and short feedback loops help teams work together.',
                'body' => "A useful remote update explains what changed, what is blocked and what will happen next. That often matters more than how long the message is.\n\nKeeping decisions in one shared place lets new teammates catch up without revisiting every meeting. For long-running work, a short changelog is surprisingly effective.\n\nMake it easy for people to ask questions. A good written update is the beginning of a conversation, not the end.",
                'published_at' => now()->subDays(12),
            ],
            [
                'slug' => 'backups-that-are-actually-useful',
                'title' => 'Backups that are actually useful',
                'category' => 'Technology',
                'author_name' => 'Daniel Rivera',
                'excerpt' => 'Why backup habits need a restore plan, not just another copy of a file.',
                'body' => "Creating a backup is only half the work. The other half is knowing how to restore it when you need the data.\n\nKeep at least one copy away from the device that holds the originals. Write down where backups live, how often they run, and who can restore them.\n\nTest a recovery with a small sample before it becomes urgent. It is much easier to learn about missing files during a quiet afternoon.",
                'published_at' => now()->subDays(7),
            ],
            [
                'slug' => 'finding-time-for-deep-work',
                'title' => 'Finding time for deep work',
                'category' => 'Lifestyle',
                'author_name' => 'Daily Blogs Editorial',
                'excerpt' => 'A calmer approach to focus, breaks and setting expectations.',
                'body' => "A long task becomes easier when you give it a clear starting point. Write down the outcome you are aiming for before opening another tab.\n\nTry setting aside a short block without notifications. When the block ends, leave yourself a note about where to resume.\n\nRest is part of the process. The goal is to make steady progress without having to start from the beginning every time.",
                'published_at' => now()->subDays(3),
            ],
        ];
        foreach ($articles as $article) {
            DB::table('blog_posts')->updateOrInsert(
                ['slug' => $article['slug']],
                $article + ['created_at' => now(), 'updated_at' => now()]
            );
        }

    }
}
