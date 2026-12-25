<?php

namespace Database\Seeders;

use Illuminate\Database\Seeder;
use Illuminate\Support\Facades\DB;
use Illuminate\Support\Facades\Hash;
use Illuminate\Support\Str;

class DatabaseSeeder extends Seeder
{
    public function run()
    {
        if (DB::table('users')->exists()) {
            return;
        }

        $now = now();

        $players = [
            [
                'id' => 1,
                'name' => 'big0us',
                'email' => 'big0us@uhc.test',
                'country' => 'Brazil',
                'bio' => 'Big0us is a man of mystery, there is not much known about him and due to winning the first UHC Season 1 Tournament, there isn\'t much footage for others to study. The only thing players can gather about this guy is what is on his <a href="https://bigous.me">blog</a> and that he can hack.',
                'password' => '$2y$10$Cuf2DxXbrTQSKYWL6n3Kbeqq6TaZ3KCgISO8FdGpsNZ5aEa6lSx6G',
            ],
            [
                'id' => 2,
                'name' => 'celesian',
                'email' => 'celesian@uhc.test',
                'country' => 'Brazil',
                'bio' => 'Celesian is a Brazilian pentester, bug bounty hunter and UHC superstar. Before Season 1, UHC was a weekly tournament; he won 11 of the 37 tournaments. He is among the top 25 Hack The Box users worldwide and is a leading Brazilian player.',
                'password' => '$2y$10$8ewqN3lE9iazbo8sFiwUleeNIbOpAMRcaMzeiXJ50wlItN2Kd5pI6',
            ],
            [
                'id' => 3,
                'name' => 'luska',
                'email' => 'luska@uhc.test',
                'country' => 'Brazil',
                'bio' => 'Luska is one of the youngest UHC qualifiers, at 17 years old. He is a promising Brazilian hacker who has been studying cybersecurity for a year and playing UHC since he first started learning.',
                'password' => '$2y$10$KdZCbzxXRsBOBHI.91XIz.O.lQQ3TqeY8uonzAumoAv6v9JVQv3g.',
            ],
            [
                'id' => 4,
                'name' => 'tinyb0y',
                'email' => 'tinyb0y@uhc.test',
                'country' => 'India',
                'bio' => 'Tinyb0y is the first non-Brazilian to qualify for UHC. He is a system administrator and blue teamer from India who also wants to move into offensive security. His defensive experience helped him win the malware reverse-engineering challenge.',
                'password' => '$2y$10$X501zxcWLKXf.OteOaPILuhMBIalFjid5bBjBkrst/cynKL/DLfiS',
            ],
            [
                'id' => 5,
                'name' => 'o-tafe',
                'email' => 'o-tafe@uhc.test',
                'country' => 'England',
                'bio' => 'O-Tafe is a 20-year-old student at the University of Birmingham.',
                'password' => '$2y$10$XIrsc.ma/p0qhvWm9.sqyOnA5184ICWNverXQVLQJD30nCw7.PyxW',
            ],
            [
                'id' => 6,
                'name' => 'watchdog',
                'email' => 'watchdog@uhc.test',
                'country' => 'England',
                'bio' => 'Watchdog is an enthusiast hacker and developer from England.',
                'password' => '$2y$10$RTbD7i5I53rofpAfr83YcOK2XsTglO01jVHZajEOSH1tGXiU8nzEq',
            ],
            [
                'id' => 7,
                'name' => 'mydonut',
                'email' => 'mydonut@uhc.test',
                'country' => 'Canada',
                'bio' => 'Mydonut is a French-Canadian who loves timbits. Hacking is mainly a hobby; he recently began studying computer science at university. He has shown strong learning ability under pressure, winning UHC tournaments and HTB Battleground.',
                'password' => '$2y$10$7DFlqs/eXGm0JPVebpPheuEx3gXPhTnRmN1Ia5wutECZg1El7cVJK',
            ],
            [
                'id' => 8,
                'name' => 'bee',
                'email' => 'bee@uhc.test',
                'country' => 'Brazil',
                'bio' => 'Bee is the most recent UHC winner. If you spoke with him in person, you would never guess that English is not his first language.',
                'password' => '$2y$10$Furn1Q0Oy8IbeCslv7.Oy.psgPoCH2ds3FZfJeQlCdxJ0WVhLKmzm',
            ],
        ];

        foreach ($players as &$player) {
            if (empty($player['password'])) {
                $player['password'] = Hash::make(Str::random(48));
            }
            $player['email_verified_at'] = null;
            $player['remember_token'] = null;
            $player['created_at'] = $now;
            $player['updated_at'] = $now;
        }
        unset($player);

        DB::table('users')->insert($players);

        // The HTB build includes a separate staff/reset account. It is not
        // one of the eight public UHC player rows shown on the dashboard.
        DB::table('users')->insert([
            'id' => 9,
            'name' => 'admin',
            'email' => 'admin@uhc.test',
            'country' => 'England',
            'bio' => 'UHC staff account.',
            'email_verified_at' => null,
            'password' => Hash::make(Str::random(48)),
            'remember_token' => null,
            'created_at' => $now,
            'updated_at' => $now,
        ]);
    }
}
