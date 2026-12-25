@extends('layout')

@section('content')
<section class="panel dashboard-panel">
    <h1>UHC Player List</h1>

    <div id="alert" class="profile-alert" style="visibility: hidden;"></div>

    <table class="player-table">
        <thead>
            <tr>
                <th>#</th>
                <th>Name</th>
                <th>Country</th>
                <th>Profile</th>
            </tr>
        </thead>
        <tbody>
            @foreach ($players as $player)
                <tr>
                    <td>{{ $player->id }}</td>
                    <td>{{ $player->name }}</td>
                    <td>{{ $player->country }}</td>
                    <td>
                        <a href="#" id="GetBio" onclick="getBio('{{ $player->id }}', '{{ md5((string) $player->id . config('altered.profile_salt')) }}'); return false;">View</a>
                    </td>
                </tr>
            @endforeach
        </tbody>
    </table>

    <form class="logout-form" method="POST" action="{{ route('logout') }}">
        @csrf
        <button type="submit">Logout</button>
    </form>
</section>

<script>
function getBio(id, secret) {
    $.ajax({
        type: 'GET',
        url: 'api/getprofile',
        data: {
            id: id,
            secret: secret
        },
        success: function (data) {
            document.getElementById('alert').style.visibility = 'visible';
            document.getElementById('alert').innerHTML = data;
        }
    });
}
</script>
@endsection
